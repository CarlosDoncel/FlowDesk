from app.models.user import UserRole
from app.tests.conftest import register_and_login, set_role


def _create_project(client, headers):
    resp = client.post("/projects", json={"name": "FlowDesk"}, headers=headers)
    return resp.json()["id"]


def test_create_task(client, db_session):
    headers = register_and_login(client, email="dev@flowdesk.dev")
    set_role(db_session, "dev@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    resp = client.post(
        "/tasks",
        json={"title": "Implement responsive layout", "project_id": project_id},
        headers=headers,
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == "Implement responsive layout"
    assert body["status"] == "todo"


def test_viewer_cannot_create_task(client, db_session):
    headers = register_and_login(client, email="dev3@flowdesk.dev")
    set_role(db_session, "dev3@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    viewer_headers = register_and_login(client, email="viewer2@flowdesk.dev")
    set_role(db_session, "viewer2@flowdesk.dev", UserRole.VIEWER)

    resp = client.post(
        "/tasks", json={"title": "Sneaky task", "project_id": project_id}, headers=viewer_headers
    )
    assert resp.status_code == 403


def test_update_task_status_moves_across_kanban_columns(client, db_session):
    headers = register_and_login(client, email="dev4@flowdesk.dev")
    set_role(db_session, "dev4@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    create_resp = client.post(
        "/tasks", json={"title": "Navbar", "project_id": project_id}, headers=headers
    )
    task_id = create_resp.json()["id"]

    resp = client.patch(f"/tasks/{task_id}/status", json={"status": "review"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "review"


def test_list_tasks_filtered_by_project(client, db_session):
    headers = register_and_login(client, email="dev5@flowdesk.dev")
    set_role(db_session, "dev5@flowdesk.dev", UserRole.DEVELOPER)
    project_a = _create_project(client, headers)
    project_b = client.post("/projects", json={"name": "Other project"}, headers=headers).json()["id"]

    client.post("/tasks", json={"title": "Task A", "project_id": project_a}, headers=headers)
    client.post("/tasks", json={"title": "Task B", "project_id": project_b}, headers=headers)

    resp = client.get(f"/tasks?project_id={project_a}", headers=headers)
    assert resp.status_code == 200
    titles = [t["title"] for t in resp.json()]
    assert titles == ["Task A"]
