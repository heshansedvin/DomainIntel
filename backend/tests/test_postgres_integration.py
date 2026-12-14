"""Opt-in integration checks for a disposable PostgreSQL database.

Set DOMAININTEL_TEST_DATABASE_URL to a dedicated empty test database. This module
refuses to run unless explicitly opted in, so ordinary test runs never touch a DB.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

URL = os.environ.get("DOMAININTEL_TEST_DATABASE_URL", "").strip()
RUN_POSTGRES = os.environ.get("DOMAININTEL_RUN_POSTGRES_TESTS") == "1" and bool(URL)
pytestmark = pytest.mark.skipif(
    not RUN_POSTGRES,
    reason="Set DOMAININTEL_RUN_POSTGRES_TESTS=1 and DOMAININTEL_TEST_DATABASE_URL for disposable PostgreSQL",
)


@pytest.fixture(scope="module")
def postgres_app():
    if not RUN_POSTGRES:
        pytest.skip("Opt-in PostgreSQL checks disabled")
    import psycopg
    from fastapi.testclient import TestClient
    from app import auth
    from app.main import app

    # Validate PostgreSQL and the safety target before any schema setup.
    if not URL.lower().startswith(("postgresql://", "postgres://")):
        pytest.fail("Integration URL must use PostgreSQL")
    from urllib.parse import urlparse
    if urlparse(URL).hostname not in {"localhost", "127.0.0.1", "::1"}:
        pytest.fail("Refusing non-local PostgreSQL endpoint; use a local disposable database")
    if os.environ.get("DATABASE_URL") == URL or os.environ.get("DOMAININTEL_DATABASE_URL") == URL:
        pytest.fail("Refusing URL also configured as the application's default database")
    from urllib.parse import urlparse
    if urlparse(URL).hostname not in {"localhost", "127.0.0.1", "::1"}:
        pytest.fail("Refusing non-local PostgreSQL endpoint; use a local disposable database")
    with psycopg.connect(URL, autocommit=True) as conn:
        identity = conn.execute("SELECT current_database(), current_setting('server_version_num')").fetchone()
        database_name, version_num = identity
        if "test" not in database_name.lower() and "disposable" not in database_name.lower():
            pytest.fail("Refusing PostgreSQL integration tests: database name must include 'test' or 'disposable'")
        # Harness runs only on an empty test database. It will not drop or alter existing objects.
        existing = conn.execute("SELECT to_regclass('public.users'), to_regclass('public.investigations')").fetchone()
        if any(existing):
            pytest.fail("Refusing to use a database that already contains users/investigations tables")

    migration_dir = Path(__file__).resolve().parents[1] / "migrations"
    migrations = sorted(migration_dir.glob("*.sql"))
    if not migrations:
        pytest.fail("No SQL migration files found")
    if [m.name for m in migrations] != sorted(m.name for m in migrations):
        pytest.fail("Migration names are not in lexical application order")
    if not any(m.name.startswith("003_") and m.name.endswith("_investigations.sql") for m in migrations):
        pytest.fail("Investigation migration 003 is missing")
    with psycopg.connect(URL, autocommit=True) as conn:
        for migration in migrations:
            with conn.cursor() as cursor:
                cursor.execute(migration.read_text(encoding="utf-8"))
        users_columns = {row[0] for row in conn.execute("SELECT column_name FROM information_schema.columns WHERE table_schema='public' AND table_name='users'").fetchall()}
        required = {"id", "github_id", "username", "email", "avatar_url", "password_hash", "email_verified", "created_at", "last_login_at"}
        if not required.issubset(users_columns):
            pytest.fail("User schema migrations did not create the columns required by native auth")
        fk = conn.execute("SELECT ccu.table_name, ccu.column_name FROM information_schema.table_constraints tc JOIN information_schema.constraint_column_usage ccu ON tc.constraint_name=ccu.constraint_name AND tc.constraint_schema=ccu.constraint_schema WHERE tc.constraint_type='FOREIGN KEY' AND tc.table_schema='public' AND tc.table_name='investigations' AND ccu.column_name='id'").fetchone()
        if fk != ("users", "id"):
            pytest.fail("Investigations user_id foreign key must reference users(id)")
        index = conn.execute("SELECT 1 FROM pg_indexes WHERE schemaname='public' AND tablename='investigations' AND indexname='investigations_user_created_idx'").fetchone()
        if not index:
            pytest.fail("Expected investigation owner/date index was not created")
        fk = conn.execute("SELECT ccu.table_name, ccu.column_name FROM information_schema.table_constraints tc JOIN information_schema.constraint_column_usage ccu ON tc.constraint_name=ccu.constraint_name AND tc.constraint_schema=ccu.constraint_schema WHERE tc.constraint_type='FOREIGN KEY' AND tc.table_schema='public' AND tc.table_name='investigations' AND tc.constraint_name LIKE '%user_id%'").fetchone()
        if fk != ("users", "id"):
            pytest.fail("Investigations user_id foreign key must reference users(id)")
        index = conn.execute("SELECT 1 FROM pg_indexes WHERE schemaname='public' AND tablename='investigations' AND indexname='investigations_user_created_idx'").fetchone()
        if not index:
            pytest.fail("Expected investigation owner/date index was not created")
        if conn.execute("SELECT data_type FROM information_schema.columns WHERE table_schema='public' AND table_name='investigations' AND column_name='results'").fetchone() != ("jsonb",):
            pytest.fail("Investigation results column must be PostgreSQL JSONB")

    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setenv("SESSION_SECRET", "postgres-integration-test-only-secret")
    monkeypatch.setenv("SMTP_HOST", "")
    monkeypatch.setenv("SMTP_FROM", "")
    monkeypatch.setattr(auth, "_db", lambda: psycopg.connect(URL))
    # main captured _db at import time; replace it explicitly for this integration app.
    import app.main as main
    monkeypatch.setattr(main, "_db", lambda: psycopg.connect(URL))
    client = TestClient(app)
    yield client, psycopg, version_num
    client.close()
    monkeypatch.undo()
    # Do not delete tables or data; caller owns cleanup of the disposable database.


def test_postgres_auth_and_investigation_lifecycle_persists_between_connections(postgres_app):
    client, psycopg, version_num = postgres_app
    registered = client.post("/api/v1/auth/register", json={
        "email": "integration@example.invalid", "username": "pgintegration", "password": "Integration-Test-Password-123"
    })
    assert registered.status_code == 201, registered.text
    cookie = client.cookies.get("domainintel_session")
    assert cookie
    created = client.post("/api/v1/investigations", json={"domain": "example.com"})
    assert created.status_code == 201, created.text
    item = created.json()
    investigation_id = item["id"]

    # The endpoint's next request obtains a new DB connection; compare via a separate one too.
    listed = client.get("/api/v1/investigations")
    assert listed.status_code == 200 and [row["id"] for row in listed.json()] == [investigation_id]
    fetched = client.get(f"/api/v1/investigations/{investigation_id}")
    assert fetched.status_code == 200 and fetched.json()["domain"] == "example.com"
    with psycopg.connect(URL) as conn:
        row = conn.execute("SELECT user_id,domain FROM investigations WHERE id=%s", (investigation_id,)).fetchone()
        assert row and row[1] == "example.com"

    original_cookie = client.cookies.get("domainintel_session")
    other = client.post("/api/v1/auth/register", json={
        "email": "other-integration@example.invalid", "username": "pgintegration2", "password": "Integration-Test-Password-456"
    })
    assert other.status_code == 201, other.text
    other_cookie = client.cookies.get("domainintel_session")
    assert client.get(f"/api/v1/investigations/{investigation_id}").status_code == 404
    client.cookies.set("domainintel_session", original_cookie)
    assert client.get(f"/api/v1/investigations/{investigation_id}").status_code == 200
    client.cookies.set("domainintel_session", other_cookie)
    assert client.delete(f"/api/v1/investigations/{investigation_id}").status_code == 404
    client.cookies.set("domainintel_session", original_cookie)
    assert client.delete(f"/api/v1/investigations/{investigation_id}").status_code == 204
    with psycopg.connect(URL) as conn:
        assert conn.execute("SELECT id FROM investigations WHERE id=%s", (investigation_id,)).fetchone() is None
    assert client.get(f"/api/v1/investigations/{investigation_id}").status_code == 404
