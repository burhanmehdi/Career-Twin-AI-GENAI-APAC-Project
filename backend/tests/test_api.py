from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


def test_register_login_flow():
    payload = {"email": "test@example.com", "full_name": "Test User", "password": "Password123"}
    response = client.post("/auth/register", json=payload)
    assert response.status_code in {200, 409}
    login = client.post("/auth/login", json={"email": payload["email"], "password": payload["password"]})
    assert login.status_code == 200
    assert login.json()["access_token"]
