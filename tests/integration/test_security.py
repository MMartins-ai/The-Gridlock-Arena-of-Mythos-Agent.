"""T071 — Security tests: JWT manipulation, auth bypass attempts."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_no_token_returns_403(async_client: AsyncClient):
    resp = await async_client.get("/creatures")
    assert resp.status_code == 403


@pytest.mark.asyncio
async def test_malformed_token_returns_401(async_client: AsyncClient):
    resp = await async_client.get(
        "/creatures", headers={"Authorization": "Bearer not.a.real.token"}
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_tampered_token_returns_401(async_client: AsyncClient, registered_user):
    token = registered_user["token"]
    # tamper with the signature
    parts = token.split(".")
    tampered = parts[0] + "." + parts[1] + ".invalidsig"
    resp = await async_client.get(
        "/creatures", headers={"Authorization": f"Bearer {tampered}"}
    )
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_sql_injection_in_email_rejected(async_client: AsyncClient):
    """Login with SQL injection attempt should return 422 (invalid email format)."""
    resp = await async_client.post(
        "/auth/login",
        json={"email": "' OR '1'='1", "password": "anything"},
    )
    # Pydantic email validation should reject this
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_xss_in_username_rejected(async_client: AsyncClient):
    """USERNAME with XSS payload must fail Pydantic pattern validation."""
    resp = await async_client.post(
        "/auth/register",
        json={
            "username": "<script>alert(1)</script>",
            "email": "xss@example.com",
            "password": "Secret123",
        },
    )
    assert resp.status_code == 422


@pytest.mark.asyncio
async def test_creature_cross_user_access_forbidden(async_client: AsyncClient, registered_user, registered_user2):
    h1 = registered_user["headers"]
    h2 = registered_user2["headers"]
    cr_resp = await async_client.post(
        "/creatures",
        json={"name": "Dragon", "creature_type": "Dragon", "power": 7, "health": 100},
        headers=h1,
    )
    creature_id = cr_resp.json()["id"]
    resp = await async_client.get(f"/creatures/{creature_id}", headers=h2)
    assert resp.status_code == 403
