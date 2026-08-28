from app.models.user import UserRole
from app.tests.conftest import register_and_login, set_role


def _create_project(client, headers):
    resp = client.post("/projects", json={"name": "FlowDesk"}, headers=headers)
    return resp.json()["id"]


def test_qa_can_create_test_case(client, db_session):
    dev_headers = register_and_login(client, email="tcdev1@flowdesk.dev")
    set_role(db_session, "tcdev1@flowdesk.dev", UserRole.DEVELOPER)
    project_id = client.post("/projects", json={"name": "FlowDesk"}, headers=dev_headers).json()["id"]

    qa_headers = register_and_login(client, email="tc1@flowdesk.dev")
    set_role(db_session, "tc1@flowdesk.dev", UserRole.QA)

    resp = client.post(
        "/tests/cases",
        json={
            "title": "User can login with valid credentials",
            "project_id": project_id,
            "steps": "1. Go to login\n2. Enter valid creds\n3. Submit",
            "expected_result": "User is redirected to dashboard",
        },
        headers=qa_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["status"] == "not_run"


def test_viewer_cannot_create_test_case(client, db_session):
    dev_headers = register_and_login(client, email="tcdev2@flowdesk.dev")
    set_role(db_session, "tcdev2@flowdesk.dev", UserRole.DEVELOPER)
    project_id = client.post("/projects", json={"name": "P"}, headers=dev_headers).json()["id"]

    viewer_headers = register_and_login(client, email="tcviewer@flowdesk.dev")
    set_role(db_session, "tcviewer@flowdesk.dev", UserRole.VIEWER)

    resp = client.post(
        "/tests/cases",
        json={"title": "Sneaky test case", "project_id": project_id},
        headers=viewer_headers,
    )
    assert resp.status_code == 403


def test_update_test_case_status_flow(client, db_session):
    dev_headers = register_and_login(client, email="tcdev3@flowdesk.dev")
    set_role(db_session, "tcdev3@flowdesk.dev", UserRole.DEVELOPER)
    project_id = client.post("/projects", json={"name": "P"}, headers=dev_headers).json()["id"]

    qa_headers = register_and_login(client, email="tc3@flowdesk.dev")
    set_role(db_session, "tc3@flowdesk.dev", UserRole.QA)

    create_resp = client.post(
        "/tests/cases",
        json={"title": "Case A", "project_id": project_id},
        headers=qa_headers,
    )
    case_id = create_resp.json()["id"]

    resp = client.patch(f"/tests/cases/{case_id}/status", json={"status": "passed"}, headers=qa_headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "passed"

    # el cambio de estado también debe quedar en el activity log
    activity_resp = client.get(f"/activity?project_id={project_id}", headers=qa_headers)
    actions = [e["action"] for e in activity_resp.json()]
    assert any("passed" in a for a in actions)


def test_create_test_run_and_list_it(client, db_session):
    dev_headers = register_and_login(client, email="tcdev4@flowdesk.dev")
    set_role(db_session, "tcdev4@flowdesk.dev", UserRole.DEVELOPER)
    project_id = client.post("/projects", json={"name": "P"}, headers=dev_headers).json()["id"]

    resp = client.post(
        "/tests/run",
        json={
            "project_id": project_id,
            "suite_name": "Unit Tests",
            "total_tests": 86,
            "passed": 84,
            "failed": 2,
        },
        headers=dev_headers,
    )
    assert resp.status_code == 201
    assert resp.json()["passed"] == 84

    list_resp = client.get(f"/tests/runs?project_id={project_id}", headers=dev_headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 1


def test_latest_run_per_suite_returns_most_recent(client, db_session):
    dev_headers = register_and_login(client, email="tcdev5@flowdesk.dev")
    set_role(db_session, "tcdev5@flowdesk.dev", UserRole.DEVELOPER)
    project_id = client.post("/projects", json={"name": "P"}, headers=dev_headers).json()["id"]

    client.post(
        "/tests/run",
        json={"project_id": project_id, "suite_name": "Unit Tests", "total_tests": 10, "passed": 8, "failed": 2},
        headers=dev_headers,
    )
    client.post(
        "/tests/run",
        json={"project_id": project_id, "suite_name": "Unit Tests", "total_tests": 10, "passed": 10, "failed": 0},
        headers=dev_headers,
    )
    client.post(
        "/tests/run",
        json={"project_id": project_id, "suite_name": "E2E Tests", "total_tests": 5, "passed": 5, "failed": 0},
        headers=dev_headers,
    )

    resp = client.get(f"/tests/runs/latest-per-suite?project_id={project_id}", headers=dev_headers)
    runs = resp.json()
    assert len(runs) == 2  # una entrada por suite
    unit_run = next(r for r in runs if r["suite_name"] == "Unit Tests")
    assert unit_run["failed"] == 0  # la más reciente, no la primera
