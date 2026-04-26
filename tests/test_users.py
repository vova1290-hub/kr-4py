import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

@pytest.fixture
def clean_db():
    from app.routers.users import clear_users_db
    clear_users_db()
    yield
    clear_users_db()

def test_create_user_success(clean_db):
    response = client.post("/users/", json={"username": "john_doe", "age": 25})
    assert response.status_code == 201
    data = response.json()
    assert "id" in data
    assert data["username"] == "john_doe"
    assert data["age"] == 25

def test_get_user_success(clean_db):
    create_response = client.post("/users/", json={"username": "jane_doe", "age": 30})
    user_id = create_response.json()["id"]
    
    response = client.get(f"/users/{user_id}")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == user_id
    assert data["username"] == "jane_doe"
    assert data["age"] == 30

def test_get_user_not_found(clean_db):
    response = client.get("/users/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "User not found"

def test_delete_user_success(clean_db):
    create_response = client.post("/users/", json={"username": "bob", "age": 35})
    user_id = create_response.json()["id"]
    
    response = client.delete(f"/users/{user_id}")
    assert response.status_code == 204

def test_delete_user_twice(clean_db):
    create_response = client.post("/users/", json={"username": "alice", "age": 28})
    user_id = create_response.json()["id"]
    
    client.delete(f"/users/{user_id}")
    response = client.delete(f"/users/{user_id}")
    assert response.status_code == 404

def test_custom_exception_a():
    response = client.get("/test/custom-exception-a")
    assert response.status_code == 400
    data = response.json()
    assert data["error_type"] == "CustomExceptionA"

def test_custom_exception_b():
    response = client.get("/test/custom-exception-b")
    assert response.status_code == 404
    data = response.json()
    assert data["error_type"] == "CustomExceptionB"

def test_validation_error():
    response = client.post("/validate-user", json={
        "username": "test",
        "age": 16,
        "email": "invalid-email",
        "password": "short"
    })
    assert response.status_code == 422
    data = response.json()
    assert data["error_type"] == "ValidationError"