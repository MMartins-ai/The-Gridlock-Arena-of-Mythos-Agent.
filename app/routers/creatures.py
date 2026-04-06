from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.repositories.creature_repository import CreatureRepository
from app.schemas.creature import (
    CreatureCreate,
    CreatureListResponse,
    CreatureResponse,
    CreatureUpdate,
)
from app.services.creature_service import CreatureService

router = APIRouter(prefix="/creatures", tags=["creatures"])


def _get_service(db: AsyncSession = Depends(get_db)) -> CreatureService:
    return CreatureService(CreatureRepository(db))


@router.post("", response_model=CreatureResponse, status_code=status.HTTP_201_CREATED)
async def create_creature(
    body: CreatureCreate,
    service: CreatureService = Depends(_get_service),
    current_user: User = Depends(get_current_user),
):
    return await service.create(body, current_user.id)


@router.get("", response_model=CreatureListResponse)
async def list_creatures(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    creature_type: str | None = Query(default=None),
    service: CreatureService = Depends(_get_service),
    current_user: User = Depends(get_current_user),
):
    return await service.list_by_owner(current_user.id, page, page_size, creature_type)


@router.get("/{creature_id}", response_model=CreatureResponse)
async def get_creature(
    creature_id: int,
    service: CreatureService = Depends(_get_service),
    current_user: User = Depends(get_current_user),
):
    return await service.get(creature_id, current_user.id)


@router.put("/{creature_id}", response_model=CreatureResponse)
async def update_creature(
    creature_id: int,
    body: CreatureUpdate,
    service: CreatureService = Depends(_get_service),
    current_user: User = Depends(get_current_user),
):
    return await service.update(creature_id, body, current_user.id)


@router.delete("/{creature_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_creature(
    creature_id: int,
    service: CreatureService = Depends(_get_service),
    current_user: User = Depends(get_current_user),
):
    await service.delete(creature_id, current_user.id)
