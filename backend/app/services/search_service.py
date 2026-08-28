from sqlalchemy.orm import Session

from app.models.project import Project
from app.models.task import Task
from app.models.bug import Bug
from app.models.test_case import TestCase
from app.models.user import User
from app.services.project_service import list_projects_for_user

MAX_PER_TYPE = 5


def global_search(db: Session, user: User, query: str) -> list[dict]:
    """
    Busca por texto en projects, tasks, bugs y test cases, limitado a los
    proyectos a los que el usuario tiene acceso (misma regla que list_projects_for_user:
    admin ve todo, el resto solo sus proyectos/donde es miembro).
    """
    if not query or len(query.strip()) < 2:
        return []

    like_pattern = f"%{query.strip()}%"
    accessible_projects = list_projects_for_user(db, user)
    project_ids = [p.id for p in accessible_projects]
    project_names = {p.id: p.name for p in accessible_projects}

    if not project_ids:
        return []

    results: list[dict] = []

    matching_projects = [p for p in accessible_projects if query.lower() in p.name.lower()][:MAX_PER_TYPE]
    for p in matching_projects:
        results.append({
            "type": "project",
            "id": p.id,
            "title": p.name,
            "subtitle": "Project",
            "project_id": p.id,
        })

    tasks = (
        db.query(Task)
        .filter(Task.project_id.in_(project_ids), Task.title.ilike(like_pattern))
        .limit(MAX_PER_TYPE)
        .all()
    )
    for t in tasks:
        results.append({
            "type": "task",
            "id": t.id,
            "title": t.title,
            "subtitle": f"Task · {project_names.get(t.project_id, '')}",
            "project_id": t.project_id,
        })

    bugs = (
        db.query(Bug)
        .filter(Bug.project_id.in_(project_ids), Bug.title.ilike(like_pattern))
        .limit(MAX_PER_TYPE)
        .all()
    )
    for b in bugs:
        results.append({
            "type": "bug",
            "id": b.id,
            "title": b.title,
            "subtitle": f"Bug · {project_names.get(b.project_id, '')}",
            "project_id": b.project_id,
        })

    test_cases = (
        db.query(TestCase)
        .filter(TestCase.project_id.in_(project_ids), TestCase.title.ilike(like_pattern))
        .limit(MAX_PER_TYPE)
        .all()
    )
    for tc in test_cases:
        results.append({
            "type": "test_case",
            "id": tc.id,
            "title": tc.title,
            "subtitle": f"Test case · {project_names.get(tc.project_id, '')}",
            "project_id": tc.project_id,
        })

    return results
