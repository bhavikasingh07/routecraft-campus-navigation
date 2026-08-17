from datetime import date

from fastapi import APIRouter, Depends, File, UploadFile
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, require_roles
from app.models.lostfound import ItemStatus, ItemType
from app.models.user import User, UserRole
from app.schemas.lostfound import LostFoundCreate, LostFoundRead
from app.services import lostfound_service

router = APIRouter(prefix="/api/lostfound", tags=["lost-found"])
admin_only = require_roles(UserRole.admin)


@router.get("", response_model=list[LostFoundRead])
def list_items(
    item_type: ItemType | None = None,
    category: str | None = None,
    status_filter: ItemStatus | None = None,
    search: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: Session = Depends(get_db),
):
    return lostfound_service.list_items(
        db,
        item_type=item_type,
        category=category,
        status_filter=status_filter,
        search=search,
        date_from=date_from,
        date_to=date_to,
    )


@router.get("/{item_id}", response_model=LostFoundRead)
def get_item(item_id: int, db: Session = Depends(get_db)):
    return lostfound_service.get_item(db, item_id)


@router.get("/{item_id}/matches", response_model=list[LostFoundRead])
def get_match_suggestions(item_id: int, db: Session = Depends(get_db)):
    item = lostfound_service.get_item(db, item_id)
    return lostfound_service.find_match_suggestions(db, item)


@router.post("", response_model=LostFoundRead, status_code=201)
def create_item(
    data: LostFoundCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return lostfound_service.create_item(db, data, reporter_id=current_user.id)


@router.post("/{item_id}/resolve", response_model=LostFoundRead)
def resolve_item(
    item_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return lostfound_service.resolve_item(db, item_id, current_user)


@router.post("/{item_id}/image", response_model=LostFoundRead)
def upload_item_image(
    item_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return lostfound_service.upload_item_image(db, item_id, current_user, file)


@router.delete("/{item_id}", status_code=204, dependencies=[Depends(admin_only)])
def delete_item(item_id: int, db: Session = Depends(get_db)):
    lostfound_service.delete_item(db, item_id)
