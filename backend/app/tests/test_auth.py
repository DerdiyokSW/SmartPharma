import pytest
from fastapi.testclient import TestClient
from app.db.models import User
from app.core.security import verify_password


def test_register_success(client: TestClient):
    """Test successful user registration."""
    response = client.post(
        "/auth/register",
        json={"email": "newuser@example.com", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_register_duplicate_email(client: TestClient, test_user: User):
    """Test registration with already existing email."""
    response = client.post(
        "/auth/register",
        json={"email": test_user.email, "password": "password123"}
    )
    assert response.status_code == 400
    assert "already registered" in response.json()["detail"].lower()


def test_register_invalid_email(client: TestClient):
    """Test registration with invalid email."""
    response = client.post(
        "/auth/register",
        json={"email": "not-an-email", "password": "password123"}
    )
    assert response.status_code == 422


def test_login_success(client: TestClient, test_user: User):
    """Test successful login."""
    response = client.post(
        "/auth/login",
        json={"email": test_user.email, "password": "testpass123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == test_user.email
    assert "access_token" in data
    assert data["token_type"] == "bearer"


def test_login_invalid_password(client: TestClient, test_user: User):
    """Test login with wrong password."""
    response = client.post(
        "/auth/login",
        json={"email": test_user.email, "password": "wrongpassword"}
    )
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]


def test_login_nonexistent_user(client: TestClient):
    """Test login with nonexistent email."""
    response = client.post(
        "/auth/login",
        json={"email": "nonexistent@example.com", "password": "password123"}
    )
    assert response.status_code == 401
    assert "Invalid credentials" in response.json()["detail"]


def test_get_current_user(authenticated_client: TestClient, test_user: User):
    """Test getting current user info."""
    response = authenticated_client.get("/auth/me")
    assert response.status_code == 200
    data = response.json()
    assert data["email"] == test_user.email
    assert data["id"] == test_user.id


def test_get_current_user_without_token(client: TestClient):
    """Test getting current user without authentication."""
    response = client.get("/auth/me")
    assert response.status_code == 403
    assert "Not authenticated" in response.json()["detail"]


def test_get_current_user_with_invalid_token(client: TestClient):
    """Test getting current user with invalid token."""
    client.headers = {"Authorization": "Bearer invalid_token"}
    response = client.get("/auth/me")
    assert response.status_code == 403
