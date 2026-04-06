"""T034 — Unit tests for CreatureService ownership checks."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from fastapi import HTTPException

from app.services.creature_service import CreatureService
from app.schemas.creature import CreatureUpdate


def _make_service(repo=None):
    return CreatureService(repo or MagicMock())


@pytest.mark.asyncio
async def test_get_not_found_raises_404():
    repo = MagicMock()
    repo.get_by_id = AsyncMock(return_value=None)
    svc = _make_service(repo)
    with pytest.raises(HTTPException) as exc:
        await svc.get(99, owner_id=1)
    assert exc.value.status_code == 404


@pytest.mark.asyncio
async def test_get_wrong_owner_raises_403():
    repo = MagicMock()
    creature = MagicMock(owner_id=2)
    repo.get_by_id = AsyncMock(return_value=creature)
    svc = _make_service(repo)
    with pytest.raises(HTTPException) as exc:
        await svc.get(1, owner_id=1)
    assert exc.value.status_code == 403


@pytest.mark.asyncio
async def test_create_delegates_to_repo():
    repo = MagicMock()
    creature = MagicMock()
    repo.create = AsyncMock(return_value=creature)
    svc = _make_service(repo)
    from app.schemas.creature import CreatureCreate
    data = CreatureCreate(name="D", creature_type="Dragon", power=5, health=100)
    result = await svc.create(data, owner_id=1)
    repo.create.assert_awaited_once_with(data, 1)
    assert result is creature
