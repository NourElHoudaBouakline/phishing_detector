from fastapi.testclient import TestClient

from app.main import app
test_app=TestClient(app)

def test_safe_url():
    response = test_app.post("/analyze", json={"url": "https://www.google.com"})
    assert response.status_code == 200
    data = response.json()
    assert data["score"] == 0
    assert data["level"] == "low"
    assert data["reasons"] == []

def test_sus_url():
    response = test_app.post("/analyze", json={"url": "http://sp1ct10-lavzaro-biz-korvuni.pages.dev/"})
    assert response.status_code == 200
    data = response.json()
    assert data["score"] == 3
    assert data["level"] == "medium"
    assert data["reasons"] == ["The site doesn't use https scheme"]

def test_empty_url():
    response = test_app.post("/analyze", json={"url": ""})
    assert response.status_code == 422
