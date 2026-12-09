from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_root():
    response = client.get("/")
    assert response.status_code == 200

def test_login_success():
    response = client.post(
        "/login",
        data={"username": "testuser", "password": "test-password-123"}
    )
    assert response.status_code == 200
    assert "access_token" in response.json()

def test_login_wrong_password():
    response = client.post(
        "/login",
        data={"username": "testuser", "password": "wrongpass"}
    )
    assert response.status_code in [400, 401]
