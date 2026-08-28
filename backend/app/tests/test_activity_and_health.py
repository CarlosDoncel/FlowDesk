from datetime import datetime, timedelta, timezone

from app.models.user import UserRole
from app.tests.conftest import register_and_login, set_role


def _create_project(client, headers):
    resp = client.post("/projects", json={"name": "FlowDesk"}, headers=headers)
    return resp.json()["id"]


def test_creating_task_logs_activity(client, db_session):
    headers = register_and_login(client, email="act1@flowdesk.dev")
    set_role(db_session, "act1@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    client.post("/tasks", json={"title": "Implement navbar", "project_id": project_id}, headers=headers)

    resp = client.get(f"/activity?project_id={project_id}", headers=headers)
    assert resp.status_code == 200
    events = resp.json()
    assert len(events) == 1
    assert "created task" in events[0]["action"]
    assert events[0]["entity_type"] == "task"


def test_moving_task_status_logs_activity(client, db_session):
    headers = register_and_login(client, email="act2@flowdesk.dev")
    set_role(db_session, "act2@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    create_resp = client.post(
        "/tasks", json={"title": "Navbar", "project_id": project_id}, headers=headers
    )
    task_id = create_resp.json()["id"]
    client.patch(f"/tasks/{task_id}/status", json={"status": "review"}, headers=headers)

    resp = client.get(f"/activity?project_id={project_id}", headers=headers)
    events = resp.json()
    # 1 evento de creación + 1 de cambio de estado
    assert len(events) == 2
    assert any("moved" in e["action"] for e in events)


def test_reporting_bug_logs_activity(client, db_session):
    headers = register_and_login(client, email="act3@flowdesk.dev")
    set_role(db_session, "act3@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    client.post("/bugs", json={"title": "Login fails", "project_id": project_id}, headers=headers)

    resp = client.get(f"/activity?project_id={project_id}", headers=headers)
    events = resp.json()
    assert len(events) == 1
    assert "reported bug" in events[0]["action"]


def test_project_health_is_healthy_by_default(client, db_session):
    headers = register_and_login(client, email="health1@flowdesk.dev")
    set_role(db_session, "health1@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    resp = client.get(f"/projects/{project_id}/health", headers=headers)
    assert resp.status_code == 200
    body = resp.json()
    assert body["health"] == "healthy"
    assert body["reasons"] == []


def test_project_health_is_critical_with_critical_bug(client, db_session):
    headers = register_and_login(client, email="health2@flowdesk.dev")
    set_role(db_session, "health2@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    client.post(
        "/bugs",
        json={"title": "Data loss on save", "project_id": project_id, "severity": "critical"},
        headers=headers,
    )

    resp = client.get(f"/projects/{project_id}/health", headers=headers)
    body = resp.json()
    assert body["health"] == "critical"
    assert body["critical_bugs_count"] == 1
    assert body["suggested_action"] is not None


def test_project_health_is_at_risk_with_overdue_task(client, db_session):
    headers = register_and_login(client, email="health3@flowdesk.dev")
    set_role(db_session, "health3@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    past_date = (datetime.now(timezone.utc) - timedelta(days=2)).isoformat()
    client.post(
        "/tasks",
        json={"title": "Overdue task", "project_id": project_id, "due_date": past_date},
        headers=headers,
    )

    resp = client.get(f"/projects/{project_id}/health", headers=headers)
    body = resp.json()
    assert body["health"] == "at_risk"
    assert body["overdue_tasks_count"] == 1
