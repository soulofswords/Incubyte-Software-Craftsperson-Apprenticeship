from app.main import create_app


def test_default_database_starts_in_a_clean_checkout(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("ADMIN_EMAIL", raising=False)
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)

    create_app()

    assert (tmp_path / "data" / "tickets.db").is_file()


def test_unconfigured_app_generates_a_unique_signing_key(tmp_path, monkeypatch):
    monkeypatch.delenv("JWT_SECRET", raising=False)
    database_url = f"sqlite:///{tmp_path / 'test.db'}"

    first = create_app(database_url=database_url)
    second = create_app(database_url=database_url)

    assert len(first.state.jwt_secret.encode()) >= 32
    assert first.state.jwt_secret != second.state.jwt_secret
