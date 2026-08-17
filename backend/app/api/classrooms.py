from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_roles
from app.models.user import UserRole
from app.schemas.classroom import ClassroomCreate, ClassroomRead, ClassroomUpdate
from app.services import classroom_service

router = APIRouter(prefix="/api/classrooms", tags=["classrooms"])
admin_only = require_roles(UserRole.admin)


@router.get("", response_model=list[ClassroomRead])
def list_classrooms(
    building_id: int | None = None,
    min_capacity: int | None = None,
    db: Session = Depends(get_db),
):
    return classroom_service.list_classrooms(db, building_id=building_id, min_capacity=min_capacity)


@router.get("/{classroom_id}", response_model=ClassroomRead)
def get_classroom(classroom_id: int, db: Session = Depends(get_db)):
    return classroom_service.get_classroom(db, classroom_id)


@router.post(
    "", response_model=ClassroomRead, status_code=201, dependencies=[Depends(admin_only)]
)
def create_classroom(data: ClassroomCreate, db: Session = Depends(get_db)):
    return classroom_service.create_classroom(db, data)


@router.patch(
    "/{classroom_id}", response_model=ClassroomRead, dependencies=[Depends(admin_only)]
)
def update_classroom(classroom_id: int, data: ClassroomUpdate, db: Session = Depends(get_db)):
    return classroom_service.update_classroom(db, classroom_id, data)


@router.delete("/{classroom_id}", status_code=204, dependencies=[Depends(admin_only)])
def delete_classroom(classroom_id: int, db: Session = Depends(get_db)):
    classroom_service.delete_classroom(db, classroom_id)
