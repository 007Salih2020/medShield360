from fastapi.testclient import TestClient
from app.main import app


def test_health():
    with TestClient(app) as client:
        assert client.get("/health").json()["synthetic_only"] is True
        assert client.get("/missing").status_code == 404
