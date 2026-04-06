"""T025-T026 — Integration tests for auth endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_register_success(async_client: AsyncClient):
    resp = await async_client.post(
        "/auth/register",
        json={"username": "newuser", "email": "new@example.com", "password": "Secret123"},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["username"] == "newuser"
    assert "id" in data


@pytest.mark.asyncio
async def test_register_duplicate_email(async_client: AsyncClient, registered_user):
    resp = await async_client.post(
        "/auth/register",
        json={"username": "other", "email": "test@example.com", "password": "Secret123"},
    )
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_login_success(async_client: AsyncClient, registered_user):
    resp = await async_client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "SecurePass123"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_login_wrong_password(async_client: AsyncClient, registered_user):
    resp = await async_client.post(
        "/auth/login",
        json={"email": "test@example.com", "password": "wrong"},
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_me_authenticated(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    resp = await async_client.get("/auth/me", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["email"] == "test@example.com"


@pytest.mark.asyncio
async def test_me_unauthenticated(async_client: AsyncClient):
    resp = await async_client.get("/auth/me")
    assert resp.status_code == 403
