from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user
from app.db.session import get_db
from app.models.user import User
from app.schemas.analytics import ProjectAnalytics
from app.services import analytics_service, project_service

router = APIRouter(prefix="/analytics", tags=["analytics"])


@router.get("/project/{project_id}", response_model=ProjectAnalytics)
def get_project_analytics(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project_service.get_project_or_404(db, project_id)  # 404 si no existe
    return analytics_service.compute_project_analytics(db, project_id)
