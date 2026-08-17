from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.route import RoutePathResponse
from app.services import route_service

router = APIRouter(prefix="/api/routes", tags=["routes"])


@router.get("/shortest-path", response_model=RoutePathResponse)
def shortest_path(
    from_building_id: int = Query(alias="from"),
    to_building_id: int = Query(alias="to"),
    db: Session = Depends(get_db),
):
    return route_service.get_shortest_path(
        db, from_building_id=from_building_id, to_building_id=to_building_id
    )
