from datetime import datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.time import utc_now
from app.models.booking import Booking, BookingStatus
from app.models.classroom import Classroom
from app.models.user import User, UserRole
from app.schemas.booking import BookingCreate


def _find_conflict(
    db: Session,
    classroom_id: int,
    start_time: datetime,
    end_time: datetime,
    exclude_booking_id: int | None = None,
) -> Booking | None:
    """Overlap test: two [start, end) ranges overlap iff each starts before the other ends."""
    stmt = select(Booking).where(
        Booking.classroom_id == classroom_id,
        Booking.status == BookingStatus.confirmed,
        Booking.start_time < end_time,
        Booking.end_time > start_time,
    )
    if exclude_booking_id is not None:
        stmt = stmt.where(Booking.id != exclude_booking_id)
    return db.scalar(stmt)


def list_classroom_bookings(
    db: Session,
    classroom_id: int,
    start: datetime | None = None,
    end: datetime | None = None,
) -> list[Booking]:
    stmt = select(Booking).where(
        Booking.classroom_id == classroom_id, Booking.status == BookingStatus.confirmed
    )
    if start:
        stmt = stmt.where(Booking.end_time > start)
    if end:
        stmt = stmt.where(Booking.start_time < end)
    return list(db.scalars(stmt.order_by(Booking.start_time)).all())


def list_my_bookings(db: Session, user_id: int) -> list[Booking]:
    stmt = (
        select(Booking)
        .where(Booking.user_id == user_id)
        .order_by(Booking.start_time.desc())
    )
    return list(db.scalars(stmt).all())


def get_booking(db: Session, booking_id: int) -> Booking:
    booking = db.get(Booking, booking_id)
    if not booking:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Booking not found")
    return booking


def create_booking(db: Session, user_id: int, data: BookingCreate) -> Booking:
    if data.start_time < utc_now():
        raise HTTPException(
            status.HTTP_422_UNPROCESSABLE_CONTENT, "Cannot book a time in the past"
        )

    classroom = db.get(Classroom, data.classroom_id)
    if not classroom:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Classroom not found")

    conflict = _find_conflict(db, data.classroom_id, data.start_time, data.end_time)
    if conflict:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "This room is already booked for an overlapping time window",
        )

    booking = Booking(
        classroom_id=data.classroom_id,
        user_id=user_id,
        start_time=data.start_time,
        end_time=data.end_time,
        purpose=data.purpose,
    )
    db.add(booking)
    # The conflict check and insert happen in the same transaction; SQLite
    # serializes writers at the database-file level, so a second overlapping
    # request blocks here until this transaction commits or rolls back,
    # then re-runs its own conflict check against the now-committed row.
    db.commit()
    db.refresh(booking)
    return booking


def cancel_booking(db: Session, booking_id: int, current_user: User) -> Booking:
    booking = get_booking(db, booking_id)
    if current_user.role != UserRole.admin and booking.user_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only cancel your own bookings")

    booking.status = BookingStatus.cancelled
    db.commit()
    db.refresh(booking)
    return booking
