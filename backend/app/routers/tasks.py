from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.core.permissions import get_current_user, require_role
from app.db.session import get_db
from app.models.user import User, UserRole
from app.schemas.task import TaskCreate, TaskRead, TaskUpdate, TaskStatusUpdate
from app.services import task_service

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=list[TaskRead])
def list_tasks(
    project_id: str | None = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return task_service.list_tasks(db, project_id)


@router.post("", response_model=TaskRead, status_code=status.HTTP_201_CREATED)
def create_task(
    data: TaskCreate,
    db: Session = Depends(get_db),
    # Viewer no puede crear tareas
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER, UserRole.QA)),
):
    return task_service.create_task(db, data, actor=current_user)


@router.put("/{task_id}", response_model=TaskRead)
def update_task(
    task_id: str,
    data: TaskUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER, UserRole.QA)),
):
    task = task_service.get_task_or_404(db, task_id)
    return task_service.update_task(db, task, data, actor=current_user)


@router.patch("/{task_id}/status", response_model=TaskRead)
def update_task_status(
    task_id: str,
    data: TaskStatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER, UserRole.QA)),
):
    task = task_service.get_task_or_404(db, task_id)
    return task_service.update_task_status(db, task, data.status, actor=current_user)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_task(
    task_id: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_role(UserRole.ADMIN, UserRole.DEVELOPER)),
):
    task = task_service.get_task_or_404(db, task_id)
    task_service.delete_task(db, task)
