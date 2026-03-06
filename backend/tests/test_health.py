import os

from fastapi.testclient import TestClient

os.environ["AUTO_BOOTSTRAP"] = "false"

from app.main import app


client = TestClient(app)


def test_health() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
