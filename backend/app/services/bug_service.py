from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.models.bug import Bug, BugStatus
from app.models.project import Project
from app.models.user import User
from app.schemas.bug import BugCreate, BugUpdate
from app.services.activity_service import log_activity
from app.services.notification_service import create_notification


def list_bugs(db: Session, project_id: str | None = None) -> list[Bug]:
    query = db.query(Bug)
    if project_id:
        query = query.filter(Bug.project_id == project_id)
    return query.all()


def get_bug_or_404(db: Session, bug_id: str) -> Bug:
    bug = db.query(Bug).filter(Bug.id == bug_id).first()
    if not bug:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Bug not found")
    return bug


def create_bug(db: Session, data: BugCreate, actor: User) -> Bug:
    bug = Bug(**data.model_dump(), reported_by=actor.id)
    db.add(bug)
    db.flush()
    log_activity(
        db,
        project_id=bug.project_id,
        user_id=actor.id,
        action=f"{actor.name} reported bug \"{bug.title}\"",
        entity_type="bug",
        entity_id=bug.id,
    )
    project = db.query(Project).filter(Project.id == bug.project_id).first()
    if project and project.owner_id != actor.id:
        create_notification(
            db,
            user_id=project.owner_id,
            type="bug_reported",
            message=f"{actor.name} reported a new bug: \"{bug.title}\"",
            related_entity_type="bug",
            related_entity_id=bug.id,
        )
    db.commit()
    db.refresh(bug)
    return bug


def update_bug(db: Session, bug: Bug, data: BugUpdate) -> Bug:
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(bug, field, value)
    db.commit()
    db.refresh(bug)
    return bug


def update_bug_status(db: Session, bug: Bug, new_status, actor: User) -> Bug:
    old_status = bug.status.value if hasattr(bug.status, "value") else bug.status
    bug.status = new_status
    db.flush()
    new_status_value = new_status.value if hasattr(new_status, "value") else new_status
    log_activity(
        db,
        project_id=bug.project_id,
        user_id=actor.id,
        action=f"{actor.name} changed \"{bug.title}\" from {old_status} to {new_status_value}",
        entity_type="bug",
        entity_id=bug.id,
    )
    if new_status == BugStatus.RETEST:
        # Avisa a quien deba re-probarlo: el assignee si existe, si no el reportero
        notify_user_id = bug.assignee_id or bug.reported_by
        if notify_user_id and notify_user_id != actor.id:
            create_notification(
                db,
                user_id=notify_user_id,
                type="bug_retest",
                message=f"Bug \"{bug.title}\" is ready for retest",
                related_entity_type="bug",
                related_entity_id=bug.id,
            )
    db.commit()
    db.refresh(bug)
    return bug


def delete_bug(db: Session, bug: Bug) -> None:
    db.delete(bug)
    db.commit()
