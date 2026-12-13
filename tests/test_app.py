
import pytest

from app import database
from app.main import app


@pytest.fixture
def client(tmp_path, monkeypatch):
    test_db = tmp_path / "test.db"
    monkeypatch.setattr(database, "DATABASE_PATH", test_db)
    database.init_db()

    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_home(client):
    response = client.get("/")

    assert response.status_code == 200
    assert response.json["status"] == "success"


def test_health(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json["status"] == "healthy"


def test_get_scans_empty(client):
    response = client.get("/api/scans")

    assert response.status_code == 200
    assert response.json["scans"] == []


def test_save_scan(client, monkeypatch):
    monkeypatch.setenv("API_TOKEN", "test-secret-token")

    scan_data = {
        "CRITICAL": 1,
        "HIGH": 2,
        "MEDIUM": 3,
        "LOW": 4,
        "UNKNOWN": 0
    }

    response = client.post(
        "/api/scans",
        json=scan_data,
        headers={"Authorization": "Bearer test-secret-token"}
    )

    assert response.status_code == 201
    assert response.json["status"] == "success"

    history = client.get("/api/scans")

    assert history.status_code == 200
    assert len(history.json["scans"]) == 1
    assert history.json["scans"][0]["total"] == 10


def test_save_scan_without_token(client, monkeypatch):
    monkeypatch.setenv("API_TOKEN", "test-secret-token")

    response = client.post(
        "/api/scans",
        json={
            "CRITICAL": 0,
            "HIGH": 0,
            "MEDIUM": 0,
            "LOW": 0,
            "UNKNOWN": 0
        }
    )

    assert response.status_code == 401


def test_save_scan_invalid_data(client, monkeypatch):
    monkeypatch.setenv("API_TOKEN", "test-secret-token")

    response = client.post(
        "/api/scans",
        json={
            "CRITICAL": -1,
            "HIGH": 2,
            "MEDIUM": 3,
            "LOW": 4,
            "UNKNOWN": 0
        },
        headers={"Authorization": "Bearer test-secret-token"}
    )

    assert response.status_code == 400
