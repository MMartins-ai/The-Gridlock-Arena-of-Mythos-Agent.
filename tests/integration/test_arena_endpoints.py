"""T045-T047 — Integration tests for arena endpoints."""
import pytest
from httpx import AsyncClient


async def _create_creature(client, headers, name, ctype, power=5, health=100):
    resp = await client.post(
        "/creatures",
        json={"name": name, "creature_type": ctype, "power": power, "health": health},
        headers=headers,
    )
    assert resp.status_code == 201
    return resp.json()["id"]


@pytest.mark.asyncio
async def test_create_arena(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    resp = await async_client.post("/arenas", json={"name": "Test Arena"}, headers=headers)
    assert resp.status_code == 201
    assert resp.json()["name"] == "Test Arena"
    assert resp.json()["status"] == "pending"


@pytest.mark.asyncio
async def test_list_arenas(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    await async_client.post("/arenas", json={"name": "Arena A"}, headers=headers)
    resp = await async_client.get("/arenas", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["total"] >= 1


@pytest.mark.asyncio
async def test_get_arena_detail(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    cr = await async_client.post("/arenas", json={"name": "Arena B"}, headers=headers)
    arena_id = cr.json()["id"]
    resp = await async_client.get(f"/arenas/{arena_id}", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "grid" in data
    assert len(data["grid"]) == 5


@pytest.mark.asyncio
async def test_add_participant(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    arena_id = (await async_client.post("/arenas", json={"name": "Arena C"}, headers=headers)).json()["id"]
    creature_id = await _create_creature(async_client, headers, "Dragon", "Dragon", 7, 100)
    resp = await async_client.post(
        f"/arenas/{arena_id}/participants",
        json={"creature_id": creature_id, "initial_x": 0, "initial_y": 0},
        headers=headers,
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["pos_x"] == 0
    assert data["is_eliminated"] is False


@pytest.mark.asyncio
async def test_add_duplicate_participant(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    arena_id = (await async_client.post("/arenas", json={"name": "Arena D"}, headers=headers)).json()["id"]
    creature_id = await _create_creature(async_client, headers, "Goblin", "Goblin", 3, 50)
    await async_client.post(
        f"/arenas/{arena_id}/participants",
        json={"creature_id": creature_id, "initial_x": 1, "initial_y": 1},
        headers=headers,
    )
    resp = await async_client.post(
        f"/arenas/{arena_id}/participants",
        json={"creature_id": creature_id, "initial_x": 2, "initial_y": 2},
        headers=headers,
    )
    assert resp.status_code == 400


@pytest.mark.asyncio
async def test_arena_not_found(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    resp = await async_client.get("/arenas/99999", headers=headers)
    assert resp.status_code == 404
