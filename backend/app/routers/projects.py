from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user, require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.project import (
    ProjectCreate,
    ProjectRead,
    ProjectUpdate,
    ProjectMemberAdd,
    ProjectMemberRead,
)
from app.services import project_service, health_service

router = APIRouter(prefix="/projects", tags=["projects"])


@router.get("", response_model=list[ProjectRead])
def list_projects(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    return project_service.list_projects_for_user(db, current_user)


@router.post("", response_model=ProjectRead, status_code=status.HTTP_201_CREATED)
def create_project(
    data: ProjectCreate,
    db: Session = Depends(get_db),
    # Solo Admin y Developer pueden crear proyectos
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER)),
):
    return project_service.create_project(db, data, owner=current_user)


@router.get("/{project_id}", response_model=ProjectRead)
def get_project(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return project_service.get_project_or_404(db, project_id)


@router.put("/{project_id}", response_model=ProjectRead)
def update_project(
    project_id: str,
    data: ProjectUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER)),
):
    project = project_service.get_project_or_404(db, project_id)
    return project_service.update_project(db, project, data)


@router.delete("/{project_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_project(
    project_id: str,
    db: Session = Depends(get_db),
    # Solo Admin puede borrar proyectos
    current_user: User = Depends(require_role(UserRole.ADMIN)),
):
    project = project_service.get_project_or_404(db, project_id)
    project_service.delete_project(db, project)


@router.get("/{project_id}/health")
def get_project_health(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project_service.get_project_or_404(db, project_id)  # 404 si no existe
    return health_service.compute_project_health(db, project_id)


@router.get("/{project_id}/members", response_model=list[ProjectMemberRead])
def list_members(
    project_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    project_service.get_project_or_404(db, project_id)
    return project_service.list_members(db, project_id)


@router.post("/{project_id}/members", response_model=ProjectMemberRead, status_code=status.HTTP_201_CREATED)
def add_member(
    project_id: str,
    data: ProjectMemberAdd,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER)),
):
    project = project_service.get_project_or_404(db, project_id)
    member = project_service.add_member_by_email(db, project, data.email, data.role_in_project)
    return {
        "id": member.id,
        "user_id": member.user_id,
        "name": member.user.name,
        "email": data.email,
        "role_in_project": member.role_in_project,
    }
