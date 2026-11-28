from fastapi.testclient import TestClient
from app.main import app
from app.config import settings


client = TestClient(app)


def test_root():

    response = client.get("/")

    assert response.status_code == 200

    assert response.json()["status"] == "running"


def test_health():

    response = client.get("/api/health")

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "ok"
    assert data["application"] == settings.app_name
    assert data["version"] == settings.app_version