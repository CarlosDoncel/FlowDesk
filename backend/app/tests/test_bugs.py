from app.models.user import UserRole
from app.tests.conftest import register_and_login, set_role


def _create_project_as_developer(client, db_session, email):
    dev_headers = register_and_login(client, email=email)
    set_role(db_session, email, UserRole.DEVELOPER)
    resp = client.post("/projects", json={"name": "FlowDesk"}, headers=dev_headers)
    return resp.json()["id"]


def test_qa_can_report_bug(client, db_session):
    project_id = _create_project_as_developer(client, db_session, "owner1@flowdesk.dev")

    qa_headers = register_and_login(client, email="qa@flowdesk.dev")
    set_role(db_session, "qa@flowdesk.dev", UserRole.QA)

    resp = client.post(
        "/bugs",
        json={
            "title": "Login button doesn't work on mobile",
            "project_id": project_id,
            "severity": "high",
            "priority": "P1",
            "environment": "Android/Chrome",
        },
        headers=qa_headers,
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["status"] == "open"
    assert body["severity"] == "high"


def test_viewer_cannot_report_bug(client, db_session):
    project_id = _create_project_as_developer(client, db_session, "owner2@flowdesk.dev")

    viewer_headers = register_and_login(client, email="viewer3@flowdesk.dev")
    set_role(db_session, "viewer3@flowdesk.dev", UserRole.VIEWER)

    resp = client.post(
        "/bugs",
        json={"title": "Sneaky bug", "project_id": project_id},
        headers=viewer_headers,
    )
    assert resp.status_code == 403


def test_bug_status_flow_to_retest(client, db_session):
    project_id = _create_project_as_developer(client, db_session, "owner3@flowdesk.dev")

    qa_headers = register_and_login(client, email="qa3@flowdesk.dev")
    set_role(db_session, "qa3@flowdesk.dev", UserRole.QA)

    create_resp = client.post(
        "/bugs", json={"title": "Avatar upload fails", "project_id": project_id}, headers=qa_headers
    )
    bug_id = create_resp.json()["id"]

    resp = client.patch(f"/bugs/{bug_id}/status", json={"status": "retest"}, headers=qa_headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "retest"


def test_bug_records_reporter(client, db_session):
    project_id = _create_project_as_developer(client, db_session, "owner4@flowdesk.dev")

    qa_headers = register_and_login(client, email="qa4@flowdesk.dev")
    set_role(db_session, "qa4@flowdesk.dev", UserRole.QA)

    resp = client.post(
        "/bugs", json={"title": "Bug with reporter", "project_id": project_id}, headers=qa_headers
    )
    body = resp.json()
    assert body["reported_by"] is not None
