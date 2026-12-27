import pytest


def test_register_success(client):
    response = client.post("/auth/register", json={
        "name": "John Doe",
        "email": "john@example.com",
        "password": "password123"
    })
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "John Doe"
    assert data["email"] == "john@example.com"
    assert "id" in data
    assert "password_hash" not in data


def test_register_duplicate_email(client):
    # First registration
    client.post("/auth/register", json={
        "name": "John Doe",
        "email": "john@example.com",
        "password": "password123"
    })
    
    # Second registration with same email
    response = client.post("/auth/register", json={
        "name": "Jane Doe",
        "email": "john@example.com",
        "password": "password456"
    })
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"]


def test_login_success(client):
    # Register first
    client.post("/auth/register", json={
        "name": "John Doe",
        "email": "john@example.com",
        "password": "password123"
    })
    
    # Login
    response = client.post("/auth/login", json={
        "email": "john@example.com",
        "password": "password123"
    })
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post("/auth/register", json={
        "name": "John Doe",
        "email": "john@example.com",
        "password": "password123"
    })
    
    response = client.post("/auth/login", json={
        "email": "john@example.com",
        "password": "wrongpassword"
    })
    assert response.status_code == 401


def test_login_nonexistent_user(client):
    response = client.post("/auth/login", json={
        "email": "nonexistent@example.com",
        "password": "password123"
    })
    assert response.status_code == 401


def test_get_current_user(client, auth_headers):
    response = client.get("/auth/me", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "test@example.com"
    assert "password_hash" not in data


def test_unauthorized_access(client):
    response = client.get("/auth/me")
    assert response.status_code == 401
