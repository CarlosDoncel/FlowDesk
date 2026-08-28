from sqlalchemy.orm import Session

from app.models.test_run import TestRun
from app.models.project import Project
from app.models.user import User
from app.schemas.test_run import TestRunCreate
from app.services.activity_service import log_activity
from app.services.notification_service import create_notification


def list_test_runs(db: Session, project_id: str, limit: int = 20) -> list[TestRun]:
    return (
        db.query(TestRun)
        .filter(TestRun.project_id == project_id)
        .order_by(TestRun.executed_at.desc())
        .limit(limit)
        .all()
    )


def create_test_run(db: Session, data: TestRunCreate, actor: User) -> TestRun:
    run = TestRun(**data.model_dump(), triggered_by=actor.id)
    db.add(run)
    db.flush()
    outcome = "passed" if run.failed == 0 else f"{run.failed} failing"
    log_activity(
        db,
        project_id=run.project_id,
        user_id=actor.id,
        action=f"Test suite \"{run.suite_name}\" ran — {run.passed}/{run.total_tests} passed ({outcome})",
        entity_type="test_run",
        entity_id=run.id,
    )
    project = db.query(Project).filter(Project.id == run.project_id).first()
    if project and project.owner_id != actor.id:
        create_notification(
            db,
            user_id=project.owner_id,
            type="test_run_finished",
            message=f"Test suite \"{run.suite_name}\" finished — {run.passed}/{run.total_tests} passed",
            related_entity_type="test_run",
            related_entity_id=run.id,
        )
    db.commit()
    db.refresh(run)
    return run


def latest_run_per_suite(db: Session, project_id: str) -> list[TestRun]:
    """
    Devuelve la ejecución más reciente de cada suite (Unit/Integration/API/E2E)
    para armar el dashboard del Testing Center.
    """
    runs = (
        db.query(TestRun)
        .filter(TestRun.project_id == project_id)
        .order_by(TestRun.executed_at.desc())
        .all()
    )
    seen: dict[str, TestRun] = {}
    for run in runs:
        if run.suite_name not in seen:
            seen[run.suite_name] = run
    return list(seen.values())
