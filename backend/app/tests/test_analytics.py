from app.models.user import UserRole
from app.tests.conftest import register_and_login, set_role


def _create_project(client, headers):
    return client.post("/projects", json={"name": "FlowDesk"}, headers=headers).json()["id"]


def test_analytics_empty_project_returns_zeroed_data(client, db_session):
    headers = register_and_login(client, email="an1@flowdesk.dev")
    set_role(db_session, "an1@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    resp = client.get(f"/analytics/project/{project_id}", headers=headers)
    assert resp.status_code == 200
    body = resp.json()
    assert len(body["tasks_completed_last_7_days"]) == 7
    assert sum(d["count"] for d in body["tasks_completed_last_7_days"]) == 0
    assert body["open_bugs_count"] == 0
    assert body["test_pass_rate"] is None
    assert body["total_test_cases"] == 0


def test_analytics_counts_tasks_by_status(client, db_session):
    headers = register_and_login(client, email="an2@flowdesk.dev")
    set_role(db_session, "an2@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    client.post("/tasks", json={"title": "Task A", "project_id": project_id}, headers=headers)
    t2 = client.post("/tasks", json={"title": "Task B", "project_id": project_id}, headers=headers).json()
    client.patch(f"/tasks/{t2['id']}/status", json={"status": "done"}, headers=headers)

    resp = client.get(f"/analytics/project/{project_id}", headers=headers)
    body = resp.json()
    assert body["tasks_by_status"]["todo"] == 1
    assert body["tasks_by_status"]["done"] == 1
    # tarea completada hoy debe contar en el último bucket de 7 días
    assert sum(d["count"] for d in body["tasks_completed_last_7_days"]) == 1


def test_analytics_counts_open_bugs_by_severity(client, db_session):
    headers = register_and_login(client, email="an3@flowdesk.dev")
    set_role(db_session, "an3@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    client.post(
        "/bugs",
        json={"title": "Bug 1", "project_id": project_id, "severity": "critical"},
        headers=headers,
    )
    client.post(
        "/bugs",
        json={"title": "Bug 2", "project_id": project_id, "severity": "critical"},
        headers=headers,
    )
    closed = client.post(
        "/bugs",
        json={"title": "Bug 3", "project_id": project_id, "severity": "critical"},
        headers=headers,
    ).json()
    client.patch(f"/bugs/{closed['id']}/status", json={"status": "closed"}, headers=headers)

    resp = client.get(f"/analytics/project/{project_id}", headers=headers)
    body = resp.json()
    # solo 2 abiertos deben contarse; el cerrado no
    assert body["bugs_by_severity"]["critical"] == 2
    assert body["open_bugs_count"] == 2


def test_analytics_computes_test_pass_rate(client, db_session):
    headers = register_and_login(client, email="an4@flowdesk.dev")
    set_role(db_session, "an4@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    c1 = client.post("/tests/cases", json={"title": "Case 1", "project_id": project_id}, headers=headers).json()
    c2 = client.post("/tests/cases", json={"title": "Case 2", "project_id": project_id}, headers=headers).json()
    client.post("/tests/cases", json={"title": "Case 3 (not run)", "project_id": project_id}, headers=headers)

    client.patch(f"/tests/cases/{c1['id']}/status", json={"status": "passed"}, headers=headers)
    client.patch(f"/tests/cases/{c2['id']}/status", json={"status": "failed"}, headers=headers)

    resp = client.get(f"/analytics/project/{project_id}", headers=headers)
    body = resp.json()
    assert body["total_test_cases"] == 3
    # 1 de 2 corridos pasó (el "not run" no cuenta para el pass rate)
    assert body["test_pass_rate"] == 0.5
