from datetime import datetime, timezone

from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus
from app.models.bug import Bug, BugSeverity, BugStatus


def compute_project_health(db: Session, project_id: str) -> dict:
    """
    Calcula el estado de salud del proyecto a partir de señales reales:
    tareas atrasadas y bugs críticos/altos abiertos.

    Nota: cuando construyamos Testing Center (Test Runs), este cálculo
    se ampliará para incluir tests fallidos, tal como se describió en
    el brief original de FlowDesk.
    """
    now = datetime.now(timezone.utc)

    tasks = db.query(Task).filter(Task.project_id == project_id).all()

    def _is_overdue(task: Task) -> bool:
        if not task.due_date or task.status == TaskStatus.DONE:
            return False
        due = task.due_date
        # SQLite (usado en tests) devuelve datetimes "naive"; Postgres los
        # devuelve "aware". Normalizamos ambos a UTC-aware antes de comparar.
        if due.tzinfo is None:
            due = due.replace(tzinfo=timezone.utc)
        return due < now

    overdue_tasks = [t for t in tasks if _is_overdue(t)]

    open_bug_statuses = [BugStatus.OPEN, BugStatus.IN_PROGRESS, BugStatus.RETEST]
    bugs = (
        db.query(Bug)
        .filter(Bug.project_id == project_id, Bug.status.in_(open_bug_statuses))
        .all()
    )
    critical_bugs = [b for b in bugs if b.severity == BugSeverity.CRITICAL]
    high_bugs = [b for b in bugs if b.severity == BugSeverity.HIGH]

    reasons: list[str] = []
    if overdue_tasks:
        reasons.append(
            f"{len(overdue_tasks)} overdue task{'s' if len(overdue_tasks) != 1 else ''}"
        )
    if critical_bugs:
        reasons.append(
            f"{len(critical_bugs)} critical bug{'s' if len(critical_bugs) != 1 else ''} open"
        )
    if high_bugs:
        reasons.append(
            f"{len(high_bugs)} high-severity bug{'s' if len(high_bugs) != 1 else ''} open"
        )

    # Reglas: critical si hay bugs críticos abiertos, o 3+ tareas atrasadas.
    # at_risk si hay cualquier tarea atrasada o cualquier bug alto/crítico.
    # healthy en cualquier otro caso.
    if critical_bugs or len(overdue_tasks) >= 3:
        health = "critical"
    elif overdue_tasks or high_bugs:
        health = "at_risk"
    else:
        health = "healthy"

    suggested_action = None
    if critical_bugs:
        suggested_action = f"Review and fix: {critical_bugs[0].title}"
    elif overdue_tasks:
        suggested_action = f"Reprioritize: {overdue_tasks[0].title}"
    elif high_bugs:
        suggested_action = f"Triage: {high_bugs[0].title}"

    return {
        "health": health,
        "reasons": reasons,
        "suggested_action": suggested_action,
        "overdue_tasks_count": len(overdue_tasks),
        "critical_bugs_count": len(critical_bugs),
        "high_bugs_count": len(high_bugs),
    }
