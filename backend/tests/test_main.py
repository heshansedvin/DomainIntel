import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_health():
    response = client.get('/health')
    assert response.status_code == 200
    assert response.json()['status'] == 'ok'

def test_investigation_requires_authentication():
    response = client.post('/api/v1/investigations', json={'domain': 'Example.COM'})
    assert response.status_code == 401
    assert response.json()['detail'] == 'Authentication required'


def test_investigation_rejects_invalid_or_expired_session(monkeypatch):
    from contextlib import contextmanager
    from app import auth

    class FakeConnection:
        def execute(self, query, params):
            assert 'expires_at > now()' in query
            return self

        def fetchone(self):
            return None

    @contextmanager
    def fake_db():
        yield FakeConnection()

    monkeypatch.setattr(auth, '_db', fake_db)
    response = client.post('/api/v1/investigations', json={'domain': 'Example.COM'}, cookies={auth.SESSION_COOKIE: 'invalid-or-expired'})
    assert response.status_code == 401
    assert response.json()['detail'] == 'Session expired'


def test_missing_session_rejected_before_database_access(monkeypatch):
    from app import auth

    monkeypatch.setattr(auth, '_db', lambda: (_ for _ in ()).throw(AssertionError('database must not be queried without a session')))
    response = client.post('/api/v1/investigations', json={'domain': 'Example.COM'})
    assert response.status_code == 401
    assert response.json()['detail'] == 'Authentication required'

def test_reject_invalid_domain():
    response = client.post('/api/v1/investigations', json={'domain': 'localhost'})
    assert response.status_code in (401, 422)


def test_database_outage_is_not_reported_as_invalid_session(monkeypatch):
    from app import auth

    def unavailable():
        raise RuntimeError("database connection unavailable")

    monkeypatch.setattr(auth, "_db", unavailable)
    monkeypatch.setattr("app.main._db", unavailable)
    response = client.post(
        '/api/v1/investigations',
        json={'domain': 'example.com'},
        cookies={auth.SESSION_COOKIE: 'syntactically-valid-session-token'},
    )
    assert response.status_code == 503
    assert response.json()['detail'] == 'Authentication database unavailable'
