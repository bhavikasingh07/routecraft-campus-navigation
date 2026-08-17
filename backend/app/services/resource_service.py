from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.resource import Bookmark, Resource, ResourceCategory
from app.schemas.resource import ResourceCreate, ResourceUpdate


def list_resources(
    db: Session, category: ResourceCategory | None = None, search: str | None = None
) -> list[Resource]:
    stmt = select(Resource)
    if category:
        stmt = stmt.where(Resource.category == category)
    if search:
        stmt = stmt.where(Resource.name.ilike(f"%{search}%"))
    return list(db.scalars(stmt.order_by(Resource.name)).all())


def get_resource(db: Session, resource_id: int) -> Resource:
    resource = db.get(Resource, resource_id)
    if not resource:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Resource not found")
    return resource


def create_resource(db: Session, data: ResourceCreate) -> Resource:
    resource = Resource(**data.model_dump())
    db.add(resource)
    db.commit()
    db.refresh(resource)
    return resource


def update_resource(db: Session, resource_id: int, data: ResourceUpdate) -> Resource:
    resource = get_resource(db, resource_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(resource, field, value)
    db.commit()
    db.refresh(resource)
    return resource


def delete_resource(db: Session, resource_id: int) -> None:
    resource = get_resource(db, resource_id)
    db.delete(resource)
    db.commit()


def bookmark_resource(db: Session, user_id: int, resource_id: int) -> None:
    get_resource(db, resource_id)
    existing = db.scalar(
        select(Bookmark).where(Bookmark.user_id == user_id, Bookmark.resource_id == resource_id)
    )
    if existing:
        return
    db.add(Bookmark(user_id=user_id, resource_id=resource_id))
    db.commit()


def unbookmark_resource(db: Session, user_id: int, resource_id: int) -> None:
    existing = db.scalar(
        select(Bookmark).where(Bookmark.user_id == user_id, Bookmark.resource_id == resource_id)
    )
    if existing:
        db.delete(existing)
        db.commit()


def list_bookmarked_resource_ids(db: Session, user_id: int) -> set[int]:
    rows = db.scalars(select(Bookmark.resource_id).where(Bookmark.user_id == user_id)).all()
    return set(rows)


def list_bookmarked_resources(db: Session, user_id: int) -> list[Resource]:
    stmt = select(Resource).join(Bookmark, Bookmark.resource_id == Resource.id).where(
        Bookmark.user_id == user_id
    )
    return list(db.scalars(stmt.order_by(Resource.name)).all())
