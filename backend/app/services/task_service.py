from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.task import Task
from app.models.user import User
from app.schemas.task import TaskCreate, TaskUpdate
from app.services.activity_service import log_activity
from app.services.notification_service import create_notification


def list_tasks(db: Session, project_id: str | None = None) -> list[Task]:
    query = db.query(Task)
    if project_id:
        query = query.filter(Task.project_id == project_id)
    return query.all()


def get_task_or_404(db: Session, task_id: str) -> Task:
    task = db.query(Task).filter(Task.id == task_id).first()
    if not task:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Task not found")
    return task


def create_task(db: Session, data: TaskCreate, actor: User) -> Task:
    task = Task(**data.model_dump())
    db.add(task)
    db.flush()
    log_activity(
        db,
        project_id=task.project_id,
        user_id=actor.id,
        action=f"{actor.name} created task \"{task.title}\"",
        entity_type="task",
        entity_id=task.id,
    )
    if task.assignee_id and task.assignee_id != actor.id:
        create_notification(
            db,
            user_id=task.assignee_id,
            type="task_assigned",
            message=f"{actor.name} assigned you to task \"{task.title}\"",
            related_entity_type="task",
            related_entity_id=task.id,
        )
    db.commit()
    db.refresh(task)
    return task


def update_task(db: Session, task: Task, data: TaskUpdate, actor: User) -> Task:
    changes = data.model_dump(exclude_unset=True)
    previous_assignee = task.assignee_id
    for field, value in changes.items():
        setattr(task, field, value)
    db.flush()
    if (
        "assignee_id" in changes
        and task.assignee_id
        and task.assignee_id != previous_assignee
        and task.assignee_id != actor.id
    ):
        create_notification(
            db,
            user_id=task.assignee_id,
            type="task_assigned",
            message=f"{actor.name} assigned you to task \"{task.title}\"",
            related_entity_type="task",
            related_entity_id=task.id,
        )
    db.commit()
    db.refresh(task)
    return task


def update_task_status(db: Session, task: Task, new_status, actor: User) -> Task:
    old_status = task.status.value if hasattr(task.status, "value") else task.status
    task.status = new_status
    db.flush()
    new_status_value = new_status.value if hasattr(new_status, "value") else new_status
    log_activity(
        db,
        project_id=task.project_id,
        user_id=actor.id,
        action=f"{actor.name} moved \"{task.title}\" from {old_status} to {new_status_value}",
        entity_type="task",
        entity_id=task.id,
    )
    db.commit()
    db.refresh(task)
    return task


def delete_task(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()
