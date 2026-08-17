from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db
from app.models.user import User
from app.schemas.booking import BookingCreate, BookingRead
from app.schemas.common import NaiveUTCDatetime
from app.services import booking_service

router = APIRouter(prefix="/api/bookings", tags=["bookings"])


@router.get("", response_model=list[BookingRead])
def list_bookings_for_classroom(
    classroom_id: int,
    start: NaiveUTCDatetime | None = None,
    end: NaiveUTCDatetime | None = None,
    db: Session = Depends(get_db),
):
    return booking_service.list_classroom_bookings(db, classroom_id, start=start, end=end)


@router.get("/me", response_model=list[BookingRead])
def list_my_bookings(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    return booking_service.list_my_bookings(db, current_user.id)


@router.post("", response_model=BookingRead, status_code=201)
def create_booking(
    data: BookingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return booking_service.create_booking(db, current_user.id, data)


@router.post("/{booking_id}/cancel", response_model=BookingRead)
def cancel_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return booking_service.cancel_booking(db, booking_id, current_user)
