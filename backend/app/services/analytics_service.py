from datetime import datetime, timedelta, timezone

from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus
from app.models.bug import Bug, BugStatus, BugSeverity
from app.models.test_case import TestCase, TestCaseStatus


def _to_utc(dt: datetime) -> datetime:
    """Normaliza datetimes naive (SQLite) a UTC-aware, igual que en health_service."""
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt


def compute_project_analytics(db: Session, project_id: str) -> dict:
    now = datetime.now(timezone.utc)
    seven_days_ago = now - timedelta(days=7)

    # --- Tasks completadas por día (últimos 7 días) ---
    done_tasks = (
        db.query(Task)
        .filter(Task.project_id == project_id, Task.status == TaskStatus.DONE)
        .all()
    )
    day_buckets: dict[str, int] = {}
    for i in range(6, -1, -1):
        day = (now - timedelta(days=i)).date().isoformat()
        day_buckets[day] = 0
    for t in done_tasks:
        completed_at = _to_utc(t.updated_at)
        if completed_at >= seven_days_ago:
            key = completed_at.date().isoformat()
            if key in day_buckets:
                day_buckets[key] += 1
    tasks_completed_last_7_days = [{"date": d, "count": c} for d, c in day_buckets.items()]

    # --- Distribución de tasks por estado ---
    all_tasks = db.query(Task).filter(Task.project_id == project_id).all()
    tasks_by_status = {s.value: 0 for s in TaskStatus}
    for t in all_tasks:
        tasks_by_status[t.status.value] += 1

    # --- Bugs abiertos por severidad ---
    open_statuses = [BugStatus.OPEN, BugStatus.IN_PROGRESS, BugStatus.RETEST]
    open_bugs = (
        db.query(Bug)
        .filter(Bug.project_id == project_id, Bug.status.in_(open_statuses))
        .all()
    )
    bugs_by_severity = {s.value: 0 for s in BugSeverity}
    for b in open_bugs:
        bugs_by_severity[b.severity.value] += 1

    # --- Test pass rate ---
    test_cases = db.query(TestCase).filter(TestCase.project_id == project_id).all()
    run_cases = [tc for tc in test_cases if tc.status != TestCaseStatus.NOT_RUN]
    passed_cases = [tc for tc in run_cases if tc.status == TestCaseStatus.PASSED]
    test_pass_rate = (len(passed_cases) / len(run_cases)) if run_cases else None

    return {
        "tasks_completed_last_7_days": tasks_completed_last_7_days,
        "tasks_by_status": tasks_by_status,
        "bugs_by_severity": bugs_by_severity,
        "open_bugs_count": len(open_bugs),
        "test_pass_rate": test_pass_rate,
        "total_test_cases": len(test_cases),
    }
