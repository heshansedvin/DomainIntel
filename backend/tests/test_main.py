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

def test_domain_validation():
    response = client.post('/api/v1/investigations', json={'domain': 'Example.COM'})
    assert response.status_code == 200
    assert response.json()['domain'] == 'example.com'

def test_reject_invalid_domain():
    response = client.post('/api/v1/investigations', json={'domain': 'localhost'})
    assert response.status_code == 422
