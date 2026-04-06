"""T056-T060 — Integration tests for battle simulation endpoints."""
import pytest
from httpx import AsyncClient


async def _setup_battle_arena(client: AsyncClient, headers: dict) -> int:
    """Create arena with 2 creatures at different positions."""
    arena_id = (await client.post("/arenas", json={"name": "Battle Test"}, headers=headers)).json()["id"]
    for name, ctype, power, x, y in [
        ("Dragon", "Dragon", 7, 0, 0),
        ("Goblin", "Goblin", 3, 4, 4),
    ]:
        creature_resp = await client.post(
            "/creatures",
            json={"name": name, "creature_type": ctype, "power": power, "health": 100},
            headers=headers,
        )
        creature_id = creature_resp.json()["id"]
        await client.post(
            f"/arenas/{arena_id}/participants",
            json={"creature_id": creature_id, "initial_x": x, "initial_y": y},
            headers=headers,
        )
    return arena_id


@pytest.mark.asyncio
async def test_simulate_all(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    arena_id = await _setup_battle_arena(async_client, headers)
    resp = await async_client.post(f"/arenas/{arena_id}/simulate", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "total_rounds" in data
    assert "rounds" in data
    assert "final_grid" in data
    assert len(data["final_grid"]) == 5


@pytest.mark.asyncio
async def test_simulate_all_already_finished_returns_409(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    arena_id = await _setup_battle_arena(async_client, headers)
    # First simulation finishes the arena
    await async_client.post(f"/arenas/{arena_id}/simulate", headers=headers)
    resp = await async_client.post(f"/arenas/{arena_id}/simulate", headers=headers)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_next_round_step_by_step(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    arena_id = await _setup_battle_arena(async_client, headers)
    finished = False
    rounds_done = 0
    while not finished:
        resp = await async_client.post(f"/arenas/{arena_id}/simulate/next-round", headers=headers)
        assert resp.status_code == 200
        data = resp.json()
        assert "round" in data
        assert "finished" in data
        finished = data["finished"]
        rounds_done += 1
        if rounds_done > 50:  # safety valve
            break
    assert finished


@pytest.mark.asyncio
async def test_next_round_on_finished_arena_returns_409(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    arena_id = await _setup_battle_arena(async_client, headers)
    await async_client.post(f"/arenas/{arena_id}/simulate", headers=headers)
    resp = await async_client.post(f"/arenas/{arena_id}/simulate/next-round", headers=headers)
    assert resp.status_code == 409


@pytest.mark.asyncio
async def test_get_scores(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    arena_id = await _setup_battle_arena(async_client, headers)
    await async_client.post(f"/arenas/{arena_id}/simulate", headers=headers)
    resp = await async_client.get(f"/arenas/{arena_id}/scores", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert "entries" in data
    assert len(data["entries"]) >= 1


@pytest.mark.asyncio
async def test_get_rounds_history(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    arena_id = await _setup_battle_arena(async_client, headers)
    await async_client.post(f"/arenas/{arena_id}/simulate", headers=headers)
    resp = await async_client.get(f"/arenas/{arena_id}/rounds", headers=headers)
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_rounds"] >= 1
    assert len(data["rounds"]) == data["total_rounds"]


@pytest.mark.asyncio
async def test_simulate_not_enough_participants(async_client: AsyncClient, registered_user):
    headers = registered_user["headers"]
    arena_id = (await async_client.post("/arenas", json={"name": "Empty Arena"}, headers=headers)).json()["id"]
    resp = await async_client.post(f"/arenas/{arena_id}/simulate", headers=headers)
    assert resp.status_code == 400
