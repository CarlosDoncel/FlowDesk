from app.models.user import UserRole
from app.tests.conftest import register_and_login, set_role


def _create_project(client, headers):
    return client.post("/projects", json={"name": "FlowDesk"}, headers=headers).json()["id"]


def test_owner_is_automatically_a_member(client, db_session):
    headers = register_and_login(client, email="mem1@flowdesk.dev")
    set_role(db_session, "mem1@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    resp = client.get(f"/projects/{project_id}/members", headers=headers)
    assert resp.status_code == 200
    members = resp.json()
    assert len(members) == 1
    assert members[0]["role_in_project"] == "owner"


def test_invite_member_by_email(client, db_session):
    owner_headers = register_and_login(client, email="mem2@flowdesk.dev")
    set_role(db_session, "mem2@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, owner_headers)

    # el invitado tiene que existir como usuario primero
    register_and_login(client, email="invitee2@flowdesk.dev")

    resp = client.post(
        f"/projects/{project_id}/members",
        json={"email": "invitee2@flowdesk.dev"},
        headers=owner_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["email"] == "invitee2@flowdesk.dev"

    members = client.get(f"/projects/{project_id}/members", headers=owner_headers).json()
    assert len(members) == 2


def test_invite_nonexistent_email_returns_404(client, db_session):
    owner_headers = register_and_login(client, email="mem3@flowdesk.dev")
    set_role(db_session, "mem3@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, owner_headers)

    resp = client.post(
        f"/projects/{project_id}/members",
        json={"email": "ghost@flowdesk.dev"},
        headers=owner_headers,
    )
    assert resp.status_code == 404


def test_invite_same_member_twice_fails(client, db_session):
    owner_headers = register_and_login(client, email="mem4@flowdesk.dev")
    set_role(db_session, "mem4@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, owner_headers)
    register_and_login(client, email="invitee4@flowdesk.dev")

    client.post(
        f"/projects/{project_id}/members", json={"email": "invitee4@flowdesk.dev"}, headers=owner_headers
    )
    resp = client.post(
        f"/projects/{project_id}/members", json={"email": "invitee4@flowdesk.dev"}, headers=owner_headers
    )
    assert resp.status_code == 400
