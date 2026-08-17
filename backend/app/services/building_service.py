from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.building import Building, BuildingCategory
from app.schemas.building import BuildingCreate, BuildingUpdate


def list_buildings(
    db: Session, category: BuildingCategory | None = None, search: str | None = None
) -> list[Building]:
    stmt = select(Building)
    if category:
        stmt = stmt.where(Building.category == category)
    if search:
        stmt = stmt.where(Building.name.ilike(f"%{search}%"))
    return list(db.scalars(stmt.order_by(Building.name)).all())


def get_building(db: Session, building_id: int) -> Building:
    building = db.get(Building, building_id)
    if not building:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Building not found")
    return building


def create_building(db: Session, data: BuildingCreate) -> Building:
    building = Building(**data.model_dump())
    db.add(building)
    db.commit()
    db.refresh(building)
    return building


def update_building(db: Session, building_id: int, data: BuildingUpdate) -> Building:
    building = get_building(db, building_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(building, field, value)
    db.commit()
    db.refresh(building)
    return building


def delete_building(db: Session, building_id: int) -> None:
    building = get_building(db, building_id)
    db.delete(building)
    db.commit()
