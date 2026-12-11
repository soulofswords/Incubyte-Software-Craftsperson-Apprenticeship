from app.main import create_app


def test_default_database_starts_in_a_clean_checkout(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("DATABASE_URL", raising=False)
    monkeypatch.delenv("ADMIN_EMAIL", raising=False)
    monkeypatch.delenv("ADMIN_PASSWORD", raising=False)

    create_app()

    assert (tmp_path / "data" / "tickets.db").is_file()
