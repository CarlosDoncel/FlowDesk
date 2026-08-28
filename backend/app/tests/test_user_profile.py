from app.models.user import UserRole
from app.tests.conftest import register_and_login, set_role


def test_user_can_update_own_name(client):
    headers = register_and_login(client, email="prof1@flowdesk.dev", name="Old Name")
    resp = client.patch("/users/me", json={"name": "New Name"}, headers=headers)
    assert resp.status_code == 200
    assert resp.json()["name"] == "New Name"

    me = client.get("/users/me", headers=headers).json()
    assert me["name"] == "New Name"


def test_non_admin_cannot_list_users(client, db_session):
    headers = register_and_login(client, email="prof2@flowdesk.dev")
    set_role(db_session, "prof2@flowdesk.dev", UserRole.DEVELOPER)
    resp = client.get("/users", headers=headers)
    assert resp.status_code == 403


def test_admin_can_list_users(client, db_session):
    admin_headers = register_and_login(client, email="admin1@flowdesk.dev")
    set_role(db_session, "admin1@flowdesk.dev", UserRole.ADMIN)
    register_and_login(client, email="prof3@flowdesk.dev")

    resp = client.get("/users", headers=admin_headers)
    assert resp.status_code == 200
    emails = [u["email"] for u in resp.json()]
    assert "admin1@flowdesk.dev" in emails
    assert "prof3@flowdesk.dev" in emails


def test_admin_can_change_another_users_role(client, db_session):
    admin_headers = register_and_login(client, email="admin2@flowdesk.dev")
    set_role(db_session, "admin2@flowdesk.dev", UserRole.ADMIN)
    other_headers = register_and_login(client, email="prof4@flowdesk.dev")
    other_id = client.get("/users/me", headers=other_headers).json()["id"]

    resp = client.patch(f"/users/{other_id}/role", json={"role": "qa"}, headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["role"] == "qa"


def test_non_admin_cannot_change_roles(client, db_session):
    dev_headers = register_and_login(client, email="dev_prof@flowdesk.dev")
    set_role(db_session, "dev_prof@flowdesk.dev", UserRole.DEVELOPER)
    other_headers = register_and_login(client, email="prof5@flowdesk.dev")
    other_id = client.get("/users/me", headers=other_headers).json()["id"]

    resp = client.patch(f"/users/{other_id}/role", json={"role": "admin"}, headers=dev_headers)
    assert resp.status_code == 403


def test_admin_cannot_change_own_role(client, db_session):
    admin_headers = register_and_login(client, email="admin3@flowdesk.dev")
    set_role(db_session, "admin3@flowdesk.dev", UserRole.ADMIN)
    my_id = client.get("/users/me", headers=admin_headers).json()["id"]

    resp = client.patch(f"/users/{my_id}/role", json={"role": "viewer"}, headers=admin_headers)
    assert resp.status_code == 400
