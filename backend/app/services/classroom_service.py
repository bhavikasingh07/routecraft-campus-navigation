from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.classroom import Classroom
from app.schemas.classroom import ClassroomCreate, ClassroomUpdate


def list_classrooms(
    db: Session, building_id: int | None = None, min_capacity: int | None = None
) -> list[Classroom]:
    stmt = select(Classroom)
    if building_id:
        stmt = stmt.where(Classroom.building_id == building_id)
    if min_capacity:
        stmt = stmt.where(Classroom.capacity >= min_capacity)
    return list(db.scalars(stmt.order_by(Classroom.room_number)).all())


def get_classroom(db: Session, classroom_id: int) -> Classroom:
    classroom = db.get(Classroom, classroom_id)
    if not classroom:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Classroom not found")
    return classroom


def create_classroom(db: Session, data: ClassroomCreate) -> Classroom:
    classroom = Classroom(**data.model_dump())
    db.add(classroom)
    db.commit()
    db.refresh(classroom)
    return classroom


def update_classroom(db: Session, classroom_id: int, data: ClassroomUpdate) -> Classroom:
    classroom = get_classroom(db, classroom_id)
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(classroom, field, value)
    db.commit()
    db.refresh(classroom)
    return classroom


def delete_classroom(db: Session, classroom_id: int) -> None:
    classroom = get_classroom(db, classroom_id)
    db.delete(classroom)
    db.commit()
