"""Shared pytest fixtures: an isolated SQLite database per test and API helpers."""

import pytest
from fastapi.testclient import TestClient

from app.main import create_app
from app.models import User, UserRole

PASSWORD = "secret123"


@pytest.fixture
def app(tmp_path):
    """Application wired to a fresh SQLite file that lives only for one test."""
    return create_app(database_url=f"sqlite:///{tmp_path / 'test.db'}", jwt_secret="test-secret")


@pytest.fixture
def client(app):
    with TestClient(app) as test_client:
        yield test_client


def register_user(client, email="user@example.com", name="Test User", password=PASSWORD):
    return client.post(
        "/api/auth/register",
        json={"name": name, "email": email, "password": password},
    )


def login_user(client, email="user@example.com", password=PASSWORD):
    response = client.post("/api/auth/login", json={"email": email, "password": password})
    return response.json()["access_token"]


def user_headers(client, email="user@example.com"):
    register_user(client, email=email)
    return {"Authorization": f"Bearer {login_user(client, email=email)}"}


def admin_headers(app, client, email="admin@example.com"):
    """Registers a user and promotes them to admin directly in the database."""
    register_user(client, email=email)
    session_factory = app.state.session_factory
    with session_factory() as session:
        user = session.query(User).filter_by(email=email).one()
        user.role = UserRole.ADMIN.value
        session.commit()
    return {"Authorization": f"Bearer {login_user(client, email=email)}"}
