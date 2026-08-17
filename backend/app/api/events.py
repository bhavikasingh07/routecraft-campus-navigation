from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, require_roles
from app.models.user import User, UserRole
from app.schemas.event import EventCreate, EventRead, EventUpdate
from app.services import event_service

router = APIRouter(prefix="/api/events", tags=["events"])
organizer_roles = require_roles(UserRole.admin, UserRole.faculty)


def _assert_can_modify(event, current_user: User) -> None:
    if current_user.role != UserRole.admin and event.organizer_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only modify your own events")


@router.get("", response_model=list[EventRead])
def list_events(
    department: str | None = None,
    upcoming_only: bool = False,
    db: Session = Depends(get_db),
):
    return event_service.list_events(db, department=department, upcoming_only=upcoming_only)


@router.get("/registrations/me", response_model=list[int])
def list_my_registrations(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    return list(event_service.list_registered_event_ids(db, current_user.id))


@router.get("/favorites/me", response_model=list[int])
def list_my_favorites(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    return list(event_service.list_favorited_event_ids(db, current_user.id))


@router.get("/{event_id}", response_model=EventRead)
def get_event(event_id: int, db: Session = Depends(get_db)):
    return event_service.get_event(db, event_id)


@router.post("", response_model=EventRead, status_code=201)
def create_event(
    data: EventCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(organizer_roles),
):
    return event_service.create_event(db, data, organizer_id=current_user.id)


@router.patch("/{event_id}", response_model=EventRead)
def update_event(
    event_id: int,
    data: EventUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = event_service.get_event(db, event_id)
    _assert_can_modify(event, current_user)
    return event_service.update_event(db, event_id, data)


@router.delete("/{event_id}", status_code=204)
def delete_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event = event_service.get_event(db, event_id)
    _assert_can_modify(event, current_user)
    event_service.delete_event(db, event_id)


@router.post("/{event_id}/register", status_code=201)
def register_for_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event_service.register_for_event(db, event_id, current_user.id)


@router.post("/{event_id}/unregister", status_code=204)
def unregister_from_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event_service.unregister_from_event(db, event_id, current_user.id)


@router.post("/{event_id}/favorite", status_code=204)
def favorite_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event_service.favorite_event(db, event_id, current_user.id)


@router.delete("/{event_id}/favorite", status_code=204)
def unfavorite_event(
    event_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    event_service.unfavorite_event(db, event_id, current_user.id)
