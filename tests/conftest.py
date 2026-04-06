import pytest
from httpx import AsyncClient, ASGITransport
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession

from app.database import Base
from app.dependencies import get_db

TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"


@pytest.fixture(scope="function")
async def async_db():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, expire_on_commit=False)
    async with session_factory() as session:
        yield session

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.drop_all)
    await engine.dispose()


@pytest.fixture(scope="function")
async def async_client(async_db: AsyncSession):
    from app.main import app

    async def override_get_db():
        yield async_db

    app.dependency_overrides[get_db] = override_get_db
    async with AsyncClient(transport=ASGITransport(app=app), base_url="http://test") as client:
        yield client
    app.dependency_overrides.clear()


@pytest.fixture(scope="function")
async def registered_user(async_client: AsyncClient) -> dict:
    """Register a user and return credentials + auth headers."""
    payload = {
        "username": "testuser",
        "email": "test@example.com",
        "password": "SecurePass123",
    }
    await async_client.post("/auth/register", json=payload)
    resp = await async_client.post(
        "/auth/login", json={"email": "test@example.com", "password": "SecurePass123"}
    )
    token = resp.json()["access_token"]
    return {
        "username": "testuser",
        "email": "test@example.com",
        "password": "SecurePass123",
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"},
    }


@pytest.fixture(scope="function")
async def registered_user2(async_client: AsyncClient) -> dict:
    """A second user with different credentials."""
    payload = {
        "username": "otheruser",
        "email": "other@example.com",
        "password": "OtherPass456",
    }
    await async_client.post("/auth/register", json=payload)
    resp = await async_client.post(
        "/auth/login", json={"email": "other@example.com", "password": "OtherPass456"}
    )
    token = resp.json()["access_token"]
    return {
        "username": "otheruser",
        "email": "other@example.com",
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"},
    }


@pytest.fixture(scope="function")
async def seeded_arena(async_client: AsyncClient, registered_user: dict) -> dict:
    """Create an arena with 2 participants at distinct positions."""
    headers = registered_user["headers"]

    c1 = (await async_client.post(
        "/creatures",
        json={"name": "Dragon", "creature_type": "Dragon", "power": 7, "health": 300},
        headers=headers,
    )).json()
    c2 = (await async_client.post(
        "/creatures",
        json={"name": "Goblin", "creature_type": "Goblin", "power": 3, "health": 100},
        headers=headers,
    )).json()

    arena = (await async_client.post(
        "/arenas", json={"name": "Test Arena"}, headers=headers
    )).json()
    arena_id = arena["id"]

    await async_client.post(
        f"/arenas/{arena_id}/participants",
        json={"creature_id": c1["id"], "initial_x": 0, "initial_y": 0},
        headers=headers,
    )
    await async_client.post(
        f"/arenas/{arena_id}/participants",
        json={"creature_id": c2["id"], "initial_x": 4, "initial_y": 4},
        headers=headers,
    )

    return {
        "arena_id": arena_id,
        "creature1_id": c1["id"],
        "creature2_id": c2["id"],
        "headers": headers,
    }
