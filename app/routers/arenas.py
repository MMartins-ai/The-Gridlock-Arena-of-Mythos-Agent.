from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.repositories.arena_repository import ArenaRepository
from app.repositories.creature_repository import CreatureRepository
from app.schemas.arena import (
    ArenaCreate,
    ArenaDetailResponse,
    ArenaResponse,
    ParticipantCreate,
    ParticipantResponse,
)
from app.services.arena_service import ArenaService

router = APIRouter(prefix="/arenas", tags=["arenas"])


def _get_service(db: AsyncSession = Depends(get_db)) -> ArenaService:
    return ArenaService(ArenaRepository(db), CreatureRepository(db))


@router.post("", response_model=ArenaResponse, status_code=status.HTTP_201_CREATED)
async def create_arena(
    body: ArenaCreate,
    service: ArenaService = Depends(_get_service),
    current_user: User = Depends(get_current_user),
):
    return await service.create_arena(body, current_user.id)


@router.get("")
async def list_arenas(
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    service: ArenaService = Depends(_get_service),
    current_user: User = Depends(get_current_user),
):
    return await service.list_arenas(current_user.id, page, page_size)


@router.get("/{arena_id}", response_model=ArenaDetailResponse)
async def get_arena(
    arena_id: int,
    service: ArenaService = Depends(_get_service),
    current_user: User = Depends(get_current_user),
):
    return await service.get_arena(arena_id, current_user.id)


@router.post(
    "/{arena_id}/participants",
    response_model=ParticipantResponse,
    status_code=status.HTTP_201_CREATED,
)
async def add_participant(
    arena_id: int,
    body: ParticipantCreate,
    service: ArenaService = Depends(_get_service),
    current_user: User = Depends(get_current_user),
):
    return await service.add_participant(arena_id, body, current_user.id)
