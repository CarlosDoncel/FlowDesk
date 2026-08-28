from app.models.user import UserRole
from app.tests.conftest import register_and_login, set_role


def test_create_project_requires_authentication(client):
    resp = client.post("/projects", json={"name": "FlowDesk", "description": "QA tool"})
    assert resp.status_code == 401


def test_developer_can_create_project(client, db_session):
    headers = register_and_login(client, email="dev@flowdesk.dev")
    set_role(db_session, "dev@flowdesk.dev", UserRole.DEVELOPER)

    resp = client.post(
        "/projects", json={"name": "FlowDesk", "description": "QA tool"}, headers=headers
    )
    assert resp.status_code == 201
    assert resp.json()["name"] == "FlowDesk"


def test_viewer_cannot_create_project(client, db_session):
    headers = register_and_login(client, email="viewer@flowdesk.dev")
    set_role(db_session, "viewer@flowdesk.dev", UserRole.VIEWER)

    resp = client.post(
        "/projects", json={"name": "FlowDesk", "description": "QA tool"}, headers=headers
    )
    assert resp.status_code == 403


def test_list_projects_returns_only_own_projects_for_non_admin(client, db_session):
    dev_headers = register_and_login(client, email="owner@flowdesk.dev")
    set_role(db_session, "owner@flowdesk.dev", UserRole.DEVELOPER)
    client.post("/projects", json={"name": "Owned project"}, headers=dev_headers)

    other_headers = register_and_login(client, email="other@flowdesk.dev")
    set_role(db_session, "other@flowdesk.dev", UserRole.DEVELOPER)

    resp = client.get("/projects", headers=other_headers)
    assert resp.status_code == 200
    assert resp.json() == []


def test_only_admin_can_delete_project(client, db_session):
    dev_headers = register_and_login(client, email="dev2@flowdesk.dev")
    set_role(db_session, "dev2@flowdesk.dev", UserRole.DEVELOPER)
    create_resp = client.post("/projects", json={"name": "To delete"}, headers=dev_headers)
    project_id = create_resp.json()["id"]

    # Developer no puede borrar
    resp = client.delete(f"/projects/{project_id}", headers=dev_headers)
    assert resp.status_code == 403

    # Admin sí puede
    admin_headers = register_and_login(client, email="admin@flowdesk.dev")
    set_role(db_session, "admin@flowdesk.dev", UserRole.ADMIN)
    resp = client.delete(f"/projects/{project_id}", headers=admin_headers)
    assert resp.status_code == 204


def test_get_nonexistent_project_returns_404(client, db_session):
    headers = register_and_login(client, email="ghost@flowdesk.dev")
    set_role(db_session, "ghost@flowdesk.dev", UserRole.ADMIN)
    resp = client.get("/projects/does-not-exist", headers=headers)
    assert resp.status_code == 404
