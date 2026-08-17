import uuid
from datetime import date
from pathlib import Path

from fastapi import HTTPException, UploadFile, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.lostfound import ItemStatus, ItemType, LostFoundItem
from app.models.user import User, UserRole
from app.schemas.lostfound import LostFoundCreate

settings = get_settings()
ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}


def list_items(
    db: Session,
    item_type: ItemType | None = None,
    category: str | None = None,
    status_filter: ItemStatus | None = None,
    search: str | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
) -> list[LostFoundItem]:
    stmt = select(LostFoundItem)
    if item_type:
        stmt = stmt.where(LostFoundItem.item_type == item_type)
    if category:
        stmt = stmt.where(LostFoundItem.category == category)
    if status_filter:
        stmt = stmt.where(LostFoundItem.status == status_filter)
    if search:
        stmt = stmt.where(LostFoundItem.title.ilike(f"%{search}%"))
    if date_from:
        stmt = stmt.where(LostFoundItem.event_date >= date_from)
    if date_to:
        stmt = stmt.where(LostFoundItem.event_date <= date_to)
    return list(db.scalars(stmt.order_by(LostFoundItem.event_date.desc())).all())


def get_item(db: Session, item_id: int) -> LostFoundItem:
    item = db.get(LostFoundItem, item_id)
    if not item:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Item not found")
    return item


def create_item(db: Session, data: LostFoundCreate, reporter_id: int) -> LostFoundItem:
    item = LostFoundItem(**data.model_dump(), reporter_id=reporter_id)
    db.add(item)
    db.commit()
    db.refresh(item)
    return item


def _assert_can_modify(item: LostFoundItem, current_user: User) -> None:
    if current_user.role != UserRole.admin and item.reporter_id != current_user.id:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "You can only modify your own reports")


def resolve_item(db: Session, item_id: int, current_user: User) -> LostFoundItem:
    item = get_item(db, item_id)
    _assert_can_modify(item, current_user)
    item.status = ItemStatus.resolved
    db.commit()
    db.refresh(item)
    return item


def delete_item(db: Session, item_id: int) -> None:
    item = get_item(db, item_id)
    db.delete(item)
    db.commit()


def upload_item_image(
    db: Session, item_id: int, current_user: User, file: UploadFile
) -> LostFoundItem:
    item = get_item(db, item_id)
    _assert_can_modify(item, current_user)

    if file.content_type not in ALLOWED_IMAGE_TYPES:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Unsupported image type")

    contents = file.file.read()
    max_bytes = settings.max_upload_size_mb * 1024 * 1024
    if len(contents) > max_bytes:
        raise HTTPException(
            status.HTTP_400_BAD_REQUEST,
            f"Image exceeds {settings.max_upload_size_mb}MB limit",
        )

    items_dir = settings.uploads_dir / "lostfound"
    items_dir.mkdir(parents=True, exist_ok=True)
    extension = Path(file.filename or "").suffix or ".jpg"
    filename = f"{uuid.uuid4().hex}{extension}"
    (items_dir / filename).write_bytes(contents)

    item.image_url = f"/uploads/lostfound/{filename}"
    db.commit()
    db.refresh(item)
    return item


def find_match_suggestions(db: Session, item: LostFoundItem, window_days: int = 7) -> list[LostFoundItem]:
    """Surfaces opposite-type items (lost<->found) in the same category within a date window."""
    opposite_type = ItemType.found if item.item_type == ItemType.lost else ItemType.lost
    stmt = select(LostFoundItem).where(
        LostFoundItem.item_type == opposite_type,
        LostFoundItem.category == item.category,
        LostFoundItem.status == ItemStatus.open,
        LostFoundItem.id != item.id,
    )
    candidates = db.scalars(stmt).all()
    return [
        c for c in candidates if abs((c.event_date - item.event_date).days) <= window_days
    ]
