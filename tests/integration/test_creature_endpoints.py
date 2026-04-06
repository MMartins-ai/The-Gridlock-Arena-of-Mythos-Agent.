"""T035-T037 — Integration tests for creature endpoints."""
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_create_creature(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    resp = await async_client.post(
        "/creatures",
        json={"name": "Dragon", "creature_type": "Dragon", "power": 7, "health": 100},
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["name"] == "Dragon"
    assert data["creature_type"] == "Dragon"


@pytest.mark.asyncio
async def test_list_creatures(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    # Create one first
    await async_client.post(
        "/creatures",
        json={"name": "Goblin", "creature_type": "Goblin", "power": 3, "health": 50},
        headers=headers,
    )
    resp = await async_client.get("/creatures", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "items" in data
    assert data["total"] >= 1


@pytest.mark.asyncio
async def test_get_creature_not_found(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    resp = await async_client.get("/creatures/99999", headers=headers)
    assert resp.status_code == 404


@pytest.mark.asyncio
async def test_update_creature(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    cr = await async_client.post(
        "/creatures",
        json={"name": "Ogre", "creature_type": "Ogre", "power": 5, "health": 80},
        headers=headers,
    )
    creature_id = cr.json()["id"]
    resp = await async_client.put(
        f"/creatures/{creature_id}",
        json={"name": "BigOgre"},
        headers=headers,
    )
    assert resp.status_code == 200
    assert resp.json()["name"] == "BigOgre"


@pytest.mark.asyncio
async def test_delete_creature(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    cr = await async_client.post(
        "/creatures",
        json={"name": "Troll", "creature_type": "Troll", "power": 4, "health": 60},
        headers=headers,
    )
    creature_id = cr.json()["id"]
    resp = await async_client.delete(f"/creatures/{creature_id}", headers=headers)
    assert resp.status_code == 204


@pytest.mark.asyncio
async def test_creature_ownership_enforcement(async_client: AsyncClient, registered_user, registered_user2):
    headers1 = registered_user["headers"]
    headers2 = registered_user2["headers"]
    cr = await async_client.post(
        "/creatures",
        json={"name": "Wizard", "creature_type": "Wizard", "power": 6, "health": 70},
        headers=headers1,
    )
    creature_id = cr.json()["id"]
    resp = await async_client.delete(f"/creatures/{creature_id}", headers=headers2)
    assert resp.status_code == 403
