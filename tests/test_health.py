from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_endpoint_returns_ok() -> None:
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_home_page_is_available() -> None:
    response = client.get("/")

    assert response.status_code == 200
    assert "Charity Donation Drive Organizer" in response.text
