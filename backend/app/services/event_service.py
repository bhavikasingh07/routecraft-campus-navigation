from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.time import utc_now
from app.models.event import Event, EventFavorite, EventRegistration, RegistrationStatus
from app.schemas.event import EventCreate, EventUpdate


def list_events(
    db: Session,
    department: str | None = None,
    upcoming_only: bool = False,
) -> list[Event]:
    stmt = select(Event)
    if department:
        stmt = stmt.where(Event.department == department)
    if upcoming_only:
        stmt = stmt.where(Event.end_time >= utc_now())
    return list(db.scalars(stmt.order_by(Event.start_time)).all())


def get_event(db: Session, event_id: int) -> Event:
    event = db.get(Event, event_id)
    if not event:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Event not found")
    return event


def create_event(db: Session, data: EventCreate, organizer_id: int) -> Event:
    event = Event(**data.model_dump(), organizer_id=organizer_id)
    db.add(event)
    db.commit()
    db.refresh(event)
    return event


def update_event(db: Session, event_id: int, data: EventUpdate) -> Event:
    event = get_event(db, event_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(event, field, value)
    db.commit()
    db.refresh(event)
    return event


def delete_event(db: Session, event_id: int) -> None:
    event = get_event(db, event_id)
    db.delete(event)
    db.commit()


def register_for_event(db: Session, event_id: int, user_id: int) -> EventRegistration:
    event = get_event(db, event_id)

    existing = db.scalar(
        select(EventRegistration).where(
            EventRegistration.event_id == event_id, EventRegistration.user_id == user_id
        )
    )
    if existing and existing.status == RegistrationStatus.registered:
        raise HTTPException(status.HTTP_409_CONFLICT, "Already registered for this event")

    if event.capacity is not None and event.registered_count >= event.capacity:
        raise HTTPException(status.HTTP_409_CONFLICT, "This event is at full capacity")

    if existing:
        existing.status = RegistrationStatus.registered
        db.commit()
        db.refresh(existing)
        return existing

    registration = EventRegistration(event_id=event_id, user_id=user_id)
    db.add(registration)
    db.commit()
    db.refresh(registration)
    return registration


def unregister_from_event(db: Session, event_id: int, user_id: int) -> None:
    registration = db.scalar(
        select(EventRegistration).where(
            EventRegistration.event_id == event_id, EventRegistration.user_id == user_id
        )
    )
    if registration and registration.status == RegistrationStatus.registered:
        registration.status = RegistrationStatus.cancelled
        db.commit()


def list_registered_event_ids(db: Session, user_id: int) -> set[int]:
    stmt = select(EventRegistration.event_id).where(
        EventRegistration.user_id == user_id,
        EventRegistration.status == RegistrationStatus.registered,
    )
    return set(db.scalars(stmt).all())


def favorite_event(db: Session, event_id: int, user_id: int) -> None:
    get_event(db, event_id)
    existing = db.scalar(
        select(EventFavorite).where(
            EventFavorite.event_id == event_id, EventFavorite.user_id == user_id
        )
    )
    if existing:
        return
    db.add(EventFavorite(event_id=event_id, user_id=user_id))
    db.commit()


def unfavorite_event(db: Session, event_id: int, user_id: int) -> None:
    existing = db.scalar(
        select(EventFavorite).where(
            EventFavorite.event_id == event_id, EventFavorite.user_id == user_id
        )
    )
    if existing:
        db.delete(existing)
        db.commit()


def list_favorited_event_ids(db: Session, user_id: int) -> set[int]:
    stmt = select(EventFavorite.event_id).where(EventFavorite.user_id == user_id)
    return set(db.scalars(stmt).all())
