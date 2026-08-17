from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_roles
from app.models.building import BuildingCategory
from app.models.user import UserRole
from app.schemas.building import BuildingCreate, BuildingRead, BuildingUpdate
from app.services import building_service

router = APIRouter(prefix="/api/buildings", tags=["buildings"])
admin_only = require_roles(UserRole.admin)


@router.get("", response_model=list[BuildingRead])
def list_buildings(
    category: BuildingCategory | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
):
    return building_service.list_buildings(db, category=category, search=search)


@router.get("/{building_id}", response_model=BuildingRead)
def get_building(building_id: int, db: Session = Depends(get_db)):
    return building_service.get_building(db, building_id)


@router.post("", response_model=BuildingRead, status_code=201, dependencies=[Depends(admin_only)])
def create_building(data: BuildingCreate, db: Session = Depends(get_db)):
    return building_service.create_building(db, data)


@router.patch(
    "/{building_id}", response_model=BuildingRead, dependencies=[Depends(admin_only)]
)
def update_building(building_id: int, data: BuildingUpdate, db: Session = Depends(get_db)):
    return building_service.update_building(db, building_id, data)


@router.delete("/{building_id}", status_code=204, dependencies=[Depends(admin_only)])
def delete_building(building_id: int, db: Session = Depends(get_db)):
    building_service.delete_building(db, building_id)
