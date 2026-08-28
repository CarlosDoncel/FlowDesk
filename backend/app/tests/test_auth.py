def test_register_creates_user(client):
    resp = client.post(
        "/auth/register",
        json={"email": "carlos@flowdesk.dev", "password": "password123", "name": "Carlos"},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["email"] == "carlos@flowdesk.dev"
    assert "password" not in body
    assert "password_hash" not in body


def test_register_rejects_duplicate_email(client):
    payload = {"email": "dup@flowdesk.dev", "password": "password123", "name": "Dup"}
    client.post("/auth/register", json=payload)
    resp = client.post("/auth/register", json=payload)
    assert resp.status_code == 400


def test_login_with_valid_credentials_returns_tokens(client):
    client.post(
        "/auth/register",
        json={"email": "laura@flowdesk.dev", "password": "password123", "name": "Laura"},
    )
    resp = client.post(
        "/auth/login", json={"email": "laura@flowdesk.dev", "password": "password123"}
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert "refresh_token" in body
    assert body["token_type"] == "bearer"


def test_login_with_invalid_password_fails(client):
    client.post(
        "/auth/register",
        json={"email": "daniel@flowdesk.dev", "password": "password123", "name": "Daniel"},
    )
    resp = client.post(
        "/auth/login", json={"email": "daniel@flowdesk.dev", "password": "wrong-password"}
    )
    assert resp.status_code == 401


def test_get_me_requires_authentication(client):
    resp = client.get("/users/me")
    assert resp.status_code == 401


def test_get_me_returns_current_user(client):
    from app.tests.conftest import register_and_login

    headers = register_and_login(client, email="me@flowdesk.dev")
    resp = client.get("/users/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "me@flowdesk.dev"


def test_refresh_token_returns_new_access_token(client):
    client.post(
        "/auth/register",
        json={"email": "refresh@flowdesk.dev", "password": "password123", "name": "R"},
    )
    login_resp = client.post(
        "/auth/login", json={"email": "refresh@flowdesk.dev", "password": "password123"}
    )
    refresh_token = login_resp.json()["refresh_token"]
    resp = client.post("/auth/refresh", json={"refresh_token": refresh_token})
    assert resp.status_code == 200
    assert "access_token" in resp.json()
