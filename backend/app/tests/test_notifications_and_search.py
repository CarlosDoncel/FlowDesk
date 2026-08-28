from app.models.user import UserRole
from app.tests.conftest import register_and_login, set_role


def _create_project(client, headers):
    return client.post("/projects", json={"name": "FlowDesk"}, headers=headers).json()["id"]


def test_assigning_task_notifies_assignee(client, db_session):
    from app.models.user import User

    owner_headers = register_and_login(client, email="owner_n1@flowdesk.dev")
    set_role(db_session, "owner_n1@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, owner_headers)

    assignee_headers = register_and_login(client, email="assignee_n1@flowdesk.dev")
    assignee = db_session.query(User).filter(User.email == "assignee_n1@flowdesk.dev").first()

    client.post(
        "/tasks",
        json={"title": "Implement navbar", "project_id": project_id, "assignee_id": assignee.id},
        headers=owner_headers,
    )

    resp = client.get("/notifications", headers=assignee_headers)
    assert resp.status_code == 200
    notifs = resp.json()
    assert len(notifs) == 1
    assert notifs[0]["type"] == "task_assigned"
    assert notifs[0]["is_read"] is False


def test_reporting_bug_notifies_project_owner(client, db_session):
    owner_headers = register_and_login(client, email="owner_n2@flowdesk.dev")
    set_role(db_session, "owner_n2@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, owner_headers)

    qa_headers = register_and_login(client, email="qa_n2@flowdesk.dev")
    set_role(db_session, "qa_n2@flowdesk.dev", UserRole.QA)

    client.post(
        "/bugs", json={"title": "Login fails", "project_id": project_id}, headers=qa_headers
    )

    resp = client.get("/notifications", headers=owner_headers)
    notifs = resp.json()
    assert len(notifs) == 1
    assert notifs[0]["type"] == "bug_reported"


def test_mark_notification_as_read(client, db_session):
    from app.models.user import User

    owner_headers = register_and_login(client, email="owner_n3@flowdesk.dev")
    set_role(db_session, "owner_n3@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, owner_headers)

    assignee_headers = register_and_login(client, email="assignee_n3@flowdesk.dev")
    assignee = db_session.query(User).filter(User.email == "assignee_n3@flowdesk.dev").first()

    client.post(
        "/tasks",
        json={"title": "Task X", "project_id": project_id, "assignee_id": assignee.id},
        headers=owner_headers,
    )
    notif_id = client.get("/notifications", headers=assignee_headers).json()[0]["id"]

    resp = client.patch(f"/notifications/{notif_id}/read", headers=assignee_headers)
    assert resp.status_code == 200
    assert resp.json()["is_read"] is True

    unread_resp = client.get("/notifications/unread-count", headers=assignee_headers)
    assert unread_resp.json()["count"] == 0


def test_cannot_mark_someone_elses_notification_as_read(client, db_session):
    from app.models.user import User

    owner_headers = register_and_login(client, email="owner_n4@flowdesk.dev")
    set_role(db_session, "owner_n4@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, owner_headers)

    assignee_headers = register_and_login(client, email="assignee_n4@flowdesk.dev")
    assignee = db_session.query(User).filter(User.email == "assignee_n4@flowdesk.dev").first()

    client.post(
        "/tasks",
        json={"title": "Task Y", "project_id": project_id, "assignee_id": assignee.id},
        headers=owner_headers,
    )
    notif_id = client.get("/notifications", headers=assignee_headers).json()[0]["id"]

    # el owner (no dueño de la notificación) intenta marcarla como leída
    resp = client.patch(f"/notifications/{notif_id}/read", headers=owner_headers)
    assert resp.status_code == 404


def test_global_search_finds_tasks_and_bugs(client, db_session):
    headers = register_and_login(client, email="search1@flowdesk.dev")
    set_role(db_session, "search1@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, headers)

    client.post(
        "/tasks", json={"title": "Implement responsive layout", "project_id": project_id}, headers=headers
    )
    client.post(
        "/bugs", json={"title": "Login button doesn't work on mobile", "project_id": project_id}, headers=headers
    )

    resp = client.get("/search?q=login", headers=headers)
    assert resp.status_code == 200
    results = resp.json()
    assert any(r["type"] == "bug" and "Login" in r["title"] for r in results)


def test_global_search_respects_project_access(client, db_session):
    owner_headers = register_and_login(client, email="search2@flowdesk.dev")
    set_role(db_session, "search2@flowdesk.dev", UserRole.DEVELOPER)
    project_id = _create_project(client, owner_headers)
    client.post(
        "/tasks", json={"title": "Secret task about unicorns", "project_id": project_id}, headers=owner_headers
    )

    other_headers = register_and_login(client, email="search3@flowdesk.dev")
    set_role(db_session, "search3@flowdesk.dev", UserRole.DEVELOPER)

    resp = client.get("/search?q=unicorns", headers=other_headers)
    assert resp.status_code == 200
    assert resp.json() == []


def test_global_search_short_query_returns_empty(client, db_session):
    headers = register_and_login(client, email="search4@flowdesk.dev")
    set_role(db_session, "search4@flowdesk.dev", UserRole.DEVELOPER)
    _create_project(client, headers)

    resp = client.get("/search?q=a", headers=headers)
    assert resp.status_code == 200
    assert resp.json() == []
