"""An admin account can be provisioned from environment configuration at startup."""

from app.main import create_app
from app.models import User
from tests.conftest import login_user


def test_admin_is_seeded_from_environment(tmp_path, monkeypatch):
    monkeypatch.setenv("ADMIN_EMAIL", "boss@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "boss-password")
    app = create_app(database_url=f"sqlite:///{tmp_path / 'seed.db'}", jwt_secret="test-secret")

    with app.state.session_factory() as session:
        admin = session.query(User).filter_by(email="boss@example.com").one()
        assert admin.role == "admin"


def test_seeding_is_idempotent(tmp_path, monkeypatch):
    monkeypatch.setenv("ADMIN_EMAIL", "boss@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "boss-password")
    url = f"sqlite:///{tmp_path / 'seed.db'}"
    create_app(database_url=url, jwt_secret="test-secret")
    app = create_app(database_url=url, jwt_secret="test-secret")

    with app.state.session_factory() as session:
        assert session.query(User).filter_by(email="boss@example.com").count() == 1


def test_seeded_admin_can_log_in(tmp_path, monkeypatch):
    from fastapi.testclient import TestClient

    monkeypatch.setenv("ADMIN_EMAIL", "boss@example.com")
    monkeypatch.setenv("ADMIN_PASSWORD", "boss-password")
    app = create_app(database_url=f"sqlite:///{tmp_path / 'seed.db'}", jwt_secret="test-secret")
    with TestClient(app) as client:
        assert login_user(client, "boss@example.com", "boss-password")
