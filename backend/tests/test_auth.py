"""Registration, login and token protection of API endpoints."""

from tests.conftest import PASSWORD, login_user, register_user, user_headers


def test_register_creates_user_and_hides_password(client):
    response = register_user(client, email="new@example.com", name="New User")

    assert response.status_code == 201
    body = response.json()
    assert body["email"] == "new@example.com"
    assert body["name"] == "New User"
    assert body["role"] == "user"
    assert "password" not in body and "password_hash" not in body


def test_register_rejects_duplicate_email(client):
    register_user(client, email="dup@example.com")

    response = register_user(client, email="dup@example.com")

    assert response.status_code == 409
    assert "already registered" in response.json()["detail"].lower()


def test_register_rejects_invalid_email(client):
    response = register_user(client, email="not-an-email")

    assert response.status_code == 422


def test_register_rejects_short_password(client):
    response = register_user(client, email="short@example.com", password="abc")

    assert response.status_code == 422


def test_login_returns_bearer_token(client):
    register_user(client, email="login@example.com")

    response = client.post(
        "/api/auth/login", json={"email": "login@example.com", "password": PASSWORD}
    )

    assert response.status_code == 200
    assert response.json()["token_type"] == "bearer"
    assert response.json()["access_token"]


def test_login_rejects_wrong_password(client):
    register_user(client, email="wrong@example.com")

    response = client.post(
        "/api/auth/login", json={"email": "wrong@example.com", "password": "not-it-123"}
    )

    assert response.status_code == 401


def test_login_rejects_unknown_email(client):
    response = client.post(
        "/api/auth/login", json={"email": "ghost@example.com", "password": PASSWORD}
    )

    assert response.status_code == 401


def test_protected_endpoint_requires_token(client):
    assert client.get("/api/events").status_code == 401


def test_protected_endpoint_rejects_invalid_token(client):
    response = client.get("/api/events", headers={"Authorization": "Bearer garbage"})

    assert response.status_code == 401


def test_protected_endpoint_accepts_valid_token(client):
    register_user(client, email="ok@example.com")
    token = login_user(client, email="ok@example.com")

    response = client.get("/api/events", headers={"Authorization": f"Bearer {token}"})

    assert response.status_code == 200


def test_me_returns_current_user(client):
    headers = user_headers(client, email="me@example.com")

    response = client.get("/api/auth/me", headers=headers)

    assert response.status_code == 200
    assert response.json()["email"] == "me@example.com"
    assert response.json()["role"] == "user"


def test_me_requires_token(client):
    assert client.get("/api/auth/me").status_code == 401
