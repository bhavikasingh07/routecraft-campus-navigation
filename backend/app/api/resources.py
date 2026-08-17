from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, get_db, require_roles
from app.models.resource import ResourceCategory
from app.models.user import User, UserRole
from app.schemas.resource import ResourceCreate, ResourceRead, ResourceUpdate
from app.services import resource_service

router = APIRouter(prefix="/api/resources", tags=["resources"])
admin_only = require_roles(UserRole.admin)


@router.get("", response_model=list[ResourceRead])
def list_resources(
    category: ResourceCategory | None = None,
    search: str | None = None,
    db: Session = Depends(get_db),
):
    return resource_service.list_resources(db, category=category, search=search)


@router.get("/bookmarks/me", response_model=list[ResourceRead])
def list_my_bookmarks(
    db: Session = Depends(get_db), current_user: User = Depends(get_current_user)
):
    return resource_service.list_bookmarked_resources(db, current_user.id)


@router.get("/{resource_id}", response_model=ResourceRead)
def get_resource(resource_id: int, db: Session = Depends(get_db)):
    return resource_service.get_resource(db, resource_id)


@router.post(
    "", response_model=ResourceRead, status_code=201, dependencies=[Depends(admin_only)]
)
def create_resource(data: ResourceCreate, db: Session = Depends(get_db)):
    return resource_service.create_resource(db, data)


@router.patch(
    "/{resource_id}", response_model=ResourceRead, dependencies=[Depends(admin_only)]
)
def update_resource(resource_id: int, data: ResourceUpdate, db: Session = Depends(get_db)):
    return resource_service.update_resource(db, resource_id, data)


@router.delete("/{resource_id}", status_code=204, dependencies=[Depends(admin_only)])
def delete_resource(resource_id: int, db: Session = Depends(get_db)):
    resource_service.delete_resource(db, resource_id)


@router.post("/{resource_id}/bookmark", status_code=204)
def bookmark_resource(
    resource_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resource_service.bookmark_resource(db, current_user.id, resource_id)


@router.delete("/{resource_id}/bookmark", status_code=204)
def unbookmark_resource(
    resource_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    resource_service.unbookmark_resource(db, current_user.id, resource_id)
