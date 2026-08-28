from sqlalchemy.orm import Session

from app.models.activity_log import ActivityLog


def log_activity(
    db: Session,
    project_id: str,
    user_id: str,
    action: str,
    entity_type: str,
    entity_id: str,
) -> ActivityLog:
    """
    Registra un evento de actividad. Se llama desde otros services
    (tasks, bugs, projects) cuando ocurre algo que vale la pena mostrar
    en el Activity Feed — ej: "Carlos moved Navbar to Review".
    No lanza excepciones: si falla el log, no debe tumbar la operación principal.
    """
    entry = ActivityLog(
        project_id=project_id,
        user_id=user_id,
        action=action,
        entity_type=entity_type,
        entity_id=entity_id,
    )
    db.add(entry)
    db.flush()
    return entry


def list_activity(db: Session, project_id: str, limit: int = 30) -> list[ActivityLog]:
    return (
        db.query(ActivityLog)
        .filter(ActivityLog.project_id == project_id)
        .order_by(ActivityLog.created_at.desc())
        .limit(limit)
        .all()
    )
