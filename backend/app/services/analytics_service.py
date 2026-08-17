from datetime import timedelta

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.time import utc_now
from app.models.booking import Booking, BookingStatus
from app.models.classroom import Classroom
from app.models.building import Building
from app.models.event import EventRegistration, RegistrationStatus
from app.models.lostfound import ItemStatus, ItemType, LostFoundItem
from app.models.user import User
from app.schemas.analytics import (
    AnalyticsSummary,
    CategoryBreakdown,
    DailyCount,
    RoomUtilization,
)

TREND_WINDOW_DAYS = 14


def _daily_counts(db: Session, date_column, extra_filters: list) -> list[DailyCount]:
    since = utc_now() - timedelta(days=TREND_WINDOW_DAYS)
    stmt = (
        select(func.strftime("%Y-%m-%d", date_column).label("day"), func.count())
        .where(date_column >= since, *extra_filters)
        .group_by("day")
        .order_by("day")
    )
    rows = db.execute(stmt).all()
    counts_by_day = {row.day: row[1] for row in rows}

    result = []
    for i in range(TREND_WINDOW_DAYS, -1, -1):
        day = (utc_now() - timedelta(days=i)).strftime("%Y-%m-%d")
        result.append(DailyCount(date=day, count=counts_by_day.get(day, 0)))
    return result


def get_analytics_summary(db: Session) -> AnalyticsSummary:
    now = utc_now()
    cutoff_7d = now - timedelta(days=7)
    cutoff_30d = now - timedelta(days=30)

    total_users = db.scalar(select(func.count()).select_from(User)) or 0

    active_7d_bookers = set(
        db.scalars(select(Booking.user_id).where(Booking.created_at >= cutoff_7d)).all()
    )
    active_7d_registrants = set(
        db.scalars(
            select(EventRegistration.user_id).where(EventRegistration.created_at >= cutoff_7d)
        ).all()
    )
    active_users_7d = len(active_7d_bookers | active_7d_registrants)

    active_30d_bookers = set(
        db.scalars(select(Booking.user_id).where(Booking.created_at >= cutoff_30d)).all()
    )
    active_30d_registrants = set(
        db.scalars(
            select(EventRegistration.user_id).where(EventRegistration.created_at >= cutoff_30d)
        ).all()
    )
    active_users_30d = len(active_30d_bookers | active_30d_registrants)

    total_bookings = (
        db.scalar(
            select(func.count()).select_from(Booking).where(Booking.status == BookingStatus.confirmed)
        )
        or 0
    )
    total_event_registrations = (
        db.scalar(
            select(func.count())
            .select_from(EventRegistration)
            .where(EventRegistration.status == RegistrationStatus.registered)
        )
        or 0
    )

    lost_items_count = (
        db.scalar(
            select(func.count()).select_from(LostFoundItem).where(LostFoundItem.item_type == ItemType.lost)
        )
        or 0
    )
    found_items_count = (
        db.scalar(
            select(func.count())
            .select_from(LostFoundItem)
            .where(LostFoundItem.item_type == ItemType.found)
        )
        or 0
    )
    total_items = lost_items_count + found_items_count
    resolved_items = (
        db.scalar(
            select(func.count())
            .select_from(LostFoundItem)
            .where(LostFoundItem.status == ItemStatus.resolved)
        )
        or 0
    )
    resolution_rate = round((resolved_items / total_items) * 100, 1) if total_items else 0.0

    bookings_over_time = _daily_counts(
        db, Booking.created_at, [Booking.status == BookingStatus.confirmed]
    )
    event_registrations_over_time = _daily_counts(
        db, EventRegistration.created_at, [EventRegistration.status == RegistrationStatus.registered]
    )

    # Two-pass aggregation avoids dialect-specific conditional-sum syntax.
    lost_by_category = dict(
        db.execute(
            select(LostFoundItem.category, func.count())
            .where(LostFoundItem.item_type == ItemType.lost)
            .group_by(LostFoundItem.category)
        ).all()
    )
    found_by_category = dict(
        db.execute(
            select(LostFoundItem.category, func.count())
            .where(LostFoundItem.item_type == ItemType.found)
            .group_by(LostFoundItem.category)
        ).all()
    )
    all_categories = sorted(set(lost_by_category) | set(found_by_category))
    lost_found_by_category = [
        CategoryBreakdown(
            category=cat,
            lost_count=lost_by_category.get(cat, 0),
            found_count=found_by_category.get(cat, 0),
        )
        for cat in all_categories
    ]

    busiest_rows = db.execute(
        select(
            Classroom.room_number,
            Building.name,
            func.count(Booking.id).label("booking_count"),
        )
        .join(Booking, Booking.classroom_id == Classroom.id)
        .join(Building, Building.id == Classroom.building_id)
        .where(Booking.status == BookingStatus.confirmed)
        .group_by(Classroom.id)
        .order_by(func.count(Booking.id).desc())
        .limit(5)
    ).all()
    busiest_classrooms = [
        RoomUtilization(room_number=row[0], building_name=row[1], booking_count=row[2])
        for row in busiest_rows
    ]

    return AnalyticsSummary(
        total_users=total_users,
        active_users_7d=active_users_7d,
        active_users_30d=active_users_30d,
        total_bookings=total_bookings,
        total_event_registrations=total_event_registrations,
        lost_items_count=lost_items_count,
        found_items_count=found_items_count,
        resolution_rate=resolution_rate,
        bookings_over_time=bookings_over_time,
        event_registrations_over_time=event_registrations_over_time,
        lost_found_by_category=lost_found_by_category,
        busiest_classrooms=busiest_classrooms,
    )
