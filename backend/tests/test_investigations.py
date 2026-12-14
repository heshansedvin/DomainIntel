import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from fastapi.testclient import TestClient
from app.main import app
from app import auth
from app.auth import current_user

REAL_CURRENT_USER = current_user

client = TestClient(app)

class FakeDB:
    records = {}
    next_id = 1
    def __init__(self, user): self.user = user
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def execute(self, query, params):
        self.query, self.params = query, params
        return self
    def fetchone(self):
        q, p = self.query, self.params
        if q.startswith('INSERT INTO investigations'):
            i = FakeDB.next_id; FakeDB.next_id += 1
            row = (i, p[1], p[2], p[3], p[4], datetime.now(timezone.utc))
            FakeDB.records[i] = (p[0], row)
            return row
        if q.startswith('SELECT'):
            entry = FakeDB.records.get(p[0])
            return entry[1] if entry and entry[0] == p[1] else None
        if q.startswith('DELETE'):
            entry = FakeDB.records.get(p[0])
            if entry and entry[0] == p[1]:
                del FakeDB.records[p[0]]
                return (p[0],)
            return None
    def fetchall(self):
        return [row for owner, row in FakeDB.records.values() if owner == self.params[0]]


def setup(monkeypatch):
    # Ensure overrides from another test cannot leak into this test.
    app.dependency_overrides.clear()
    FakeDB.records = {}; FakeDB.next_id = 1
    monkeypatch.setattr(auth, '_db', lambda: FakeDB(1))
    monkeypatch.setattr('app.main._db', lambda: FakeDB(1))
    app.dependency_overrides[REAL_CURRENT_USER] = lambda: {"id": 1}
    return client


def teardown_function():
    app.dependency_overrides.clear()
    app.dependency_overrides[REAL_CURRENT_USER] = lambda: {"id": 1}
    return client


def teardown_function():
    app.dependency_overrides.clear()
    app.dependency_overrides[REAL_CURRENT_USER] = lambda: {"id": 1}
    return client



def test_owned_investigation_create_list_get_delete_and_isolation(monkeypatch):
    c = setup(monkeypatch)
    created = c.post('/api/v1/investigations', json={'domain':'example.com'} )
    assert created.status_code == 201
    item = created.json()
    assert item['domain'] == 'example.com'
    assert c.get('/api/v1/investigations').json() == [item]
    iid = item['id']
    app.dependency_overrides[REAL_CURRENT_USER] = lambda: {"id": 2}
    assert c.get(f'/api/v1/investigations/{iid}').status_code == 404
    assert c.delete(f'/api/v1/investigations/{iid}').status_code == 404
    app.dependency_overrides[REAL_CURRENT_USER] = lambda: {"id": 1}
    assert c.get(f'/api/v1/investigations/{iid}').json() == item
    assert c.delete(f'/api/v1/investigations/{iid}').status_code == 204
    assert c.get(f'/api/v1/investigations/{iid}').status_code == 404
