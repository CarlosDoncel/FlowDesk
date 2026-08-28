from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user, require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.bug import BugCreate, BugRead, BugUpdate, BugStatusUpdate
from app.services import bug_service

router = APIRouter(prefix="/bugs", tags=["bugs"])


@router.get("", response_model=list[BugRead])
def list_bugs(
    project_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return bug_service.list_bugs(db, project_id)


@router.post("", response_model=BugRead, status_code=status.HTTP_201_CREATED)
def create_bug(
    data: BugCreate,
    db: Session = Depends(get_db),
    # Solo QA y Developer pueden reportar bugs
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER, UserRole.QA)),
):
    return bug_service.create_bug(db, data, actor=current_user)


@router.put("/{bug_id}", response_model=BugRead)
def update_bug(
    bug_id: str,
    data: BugUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER, UserRole.QA)),
):
    bug = bug_service.get_bug_or_404(db, bug_id)
    return bug_service.update_bug(db, bug, data)


@router.patch("/{bug_id}/status", response_model=BugRead)
def update_bug_status(
    bug_id: str,
    data: BugStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER, UserRole.QA)),
):
    bug = bug_service.get_bug_or_404(db, bug_id)
    return bug_service.update_bug_status(db, bug, data.status, actor=current_user)


@router.delete("/{bug_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_bug(
    bug_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.QA)),
):
    bug = bug_service.get_bug_or_404(db, bug_id)
    bug_service.delete_bug(db, bug)
