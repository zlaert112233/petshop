from fastapi.testclient import TestClient

from app.main import app


def test_root_returns_api_status():
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert response.json() == {
        "service": "FinMatrix Financial Agent API",
        "status": "ok",
        "docs": "/docs",
        "frontend": "Run the Vue app from ./front",
    }
