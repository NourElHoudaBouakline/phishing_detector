from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health_endpoint():
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_analyze_google():
    response = client.post(
        "/analyze",
        json={"url": "https://www.google.com"}
    )

    assert response.status_code == 200

    data = response.json()

    assert "score" in data
    assert "level" in data
    assert "prediction" in data
    assert "probability" in data
    assert "risk_level" in data
    assert "agreement" in data


def test_analyze_missing_url():
    response = client.post("/analyze", json={})

    assert response.status_code == 422

def test_analyze_invalid_url():
    response = client.post(
        "/analyze",
        json={"url": "ftp://example.com"}
    )

    assert response.status_code == 400
    
def test_analyze_empty_url():
    response = client.post(
        "/analyze",
        json={"url": ""}
    )

    assert response.status_code == 422
    
def test_analyze_url_too_long():
    response = client.post(
        "/analyze",
        json={"url": "https://example.com/" + "a" * 2050}
    )

    assert response.status_code == 422