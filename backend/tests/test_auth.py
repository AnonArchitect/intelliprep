"""
Tests for authentication endpoints.
"""
import pytest
from fastapi import status
from httpx import AsyncClient

from tests.conftest import TEST_USER_EMAIL, TEST_USER_PASSWORD


@pytest.mark.asyncio
async def test_signup_success(async_client: AsyncClient):
    """Test successful user registration"""
    response = await async_client.post(
        "/auth/signup",
        json={"email": "newuser@example.com", "password": "newpassword123"}
    )
    
    assert response.status_code == status.HTTP_201_CREATED
    assert "message" in response.json()
    assert response.json()["message"] == "User created successfully"


@pytest.mark.asyncio
async def test_signup_existing_user(async_client: AsyncClient):
    """Test registration with existing email"""
    # First create a user
    await async_client.post(
        "/auth/signup",
        json={"email": "duplicate@example.com", "password": "password123"}
    )
    
    # Try to create the same user again
    response = await async_client.post(
        "/auth/signup",
        json={"email": "duplicate@example.com", "password": "password123"}
    )
    
    assert response.status_code == status.HTTP_409_CONFLICT
    assert "detail" in response.json()
    assert response.json()["detail"] == "Email already registered"


@pytest.mark.asyncio
async def test_login_success(async_client: AsyncClient):
    """Test successful login"""
    response = await async_client.post(
        "/auth/login",
        data={"username": TEST_USER_EMAIL, "password": TEST_USER_PASSWORD}
    )
    
    assert response.status_code == status.HTTP_200_OK
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_invalid_credentials(async_client: AsyncClient):
    """Test login with invalid credentials"""
    response = await async_client.post(
        "/auth/login",
        data={"username": TEST_USER_EMAIL, "password": "wrongpassword"}
    )
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "detail" in response.json()
    assert response.json()["detail"] == "Incorrect email or password"


@pytest.mark.asyncio
async def test_protected_route_without_token(async_client: AsyncClient):
    """Test accessing protected route without token"""
    # Try to access a protected route without token
    response = await async_client.get("/resume/1")
    
    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert "detail" in response.json()
    assert response.json()["detail"] == "Not authenticated"


@pytest.mark.asyncio
async def test_protected_route_with_token(async_client: AsyncClient):
    """Test accessing protected route with valid token"""
    # Login to get token
    login_response = await async_client.post(
        "/auth/login",
        data={"username": TEST_USER_EMAIL, "password": TEST_USER_PASSWORD}
    )
    
    token = login_response.json()["access_token"]
    
    # Access protected route with token
    # Note: This will still fail with 404 since the resume doesn't exist,
    # but it should pass authentication
    response = await async_client.get(
        "/resume/1",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    assert response.status_code == status.HTTP_404_NOT_FOUND  # Not 401
