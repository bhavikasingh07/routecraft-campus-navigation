from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.api.deps import get_db, require_roles
from app.models.user import UserRole
from app.schemas.analytics import AnalyticsSummary
from app.services import analytics_service

router = APIRouter(prefix="/api/analytics", tags=["analytics"])
admin_only = require_roles(UserRole.admin)


@router.get("/summary", response_model=AnalyticsSummary, dependencies=[Depends(admin_only)])
def get_summary(db: Session = Depends(get_db)):
    return analytics_service.get_analytics_summary(db)
