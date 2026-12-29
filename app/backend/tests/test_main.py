from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_root_endpoint():
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "running"


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_readiness_endpoint(monkeypatch):
    from unittest.mock import MagicMock
    import app.main as main

    mock_context = MagicMock()
    monkeypatch.setattr(
        main.engine,
        "connect",
        lambda: mock_context,
    )

    response = client.get("/ready")

    assert response.status_code == 200
    assert response.json()["status"] == "ready"
    assert response.json()["database"] == "connected"


def test_readiness_database_failure(monkeypatch):
    import app.main as main

    def mock_connection_error():
        raise Exception("Database connection failed")

    monkeypatch.setattr(
        main.engine,
        "connect",
        mock_connection_error,
    )

    response = client.get("/ready")

    assert response.status_code == 503
    assert response.json()["detail"]["status"] == "not_ready"
    assert response.json()["detail"]["database"] == "disconnected"
