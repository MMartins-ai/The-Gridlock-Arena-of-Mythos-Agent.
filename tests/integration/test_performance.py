"""T072 — Performance / load-like tests.
Verify health endpoint responds fast and creature list paginates correctly.
"""
import time
import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_health_responds_quickly(async_client: AsyncClient):
    start = time.monotonic()
    resp = await async_client.get("/health")
    elapsed = time.monotonic() - start
    assert resp.status_code == 200
    assert elapsed < 2.0  # should respond within 2 seconds


@pytest.mark.asyncio
async def test_creature_list_pagination(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    # Seed 5 creatures
    for i in range(5):
        await async_client.post(
            "/creatures",
            json={"name": f"Creature{i}", "creature_type": "Dragon", "power": i + 1, "health": 100},
            headers=headers,
        )
    # Page 1 with page_size=2
    resp = await async_client.get("/creatures?page=1&page_size=2", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) <= 2
    assert data["total"] >= 5


@pytest.mark.asyncio
async def test_arena_list_pagination(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    for i in range(3):
        await async_client.post("/arenas", json={"name": f"Arena{i}"}, headers=headers)
    resp = await async_client.get("/arenas?page=1&page_size=2", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["items"]) <= 2
