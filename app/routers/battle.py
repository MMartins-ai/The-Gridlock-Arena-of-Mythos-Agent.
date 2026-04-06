from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.dependencies import get_current_user, get_db
from app.models.user import User
from app.repositories.battle_repository import BattleRepository
from app.schemas.battle import (
    NextRoundResponse,
    RoundsHistoryResponse,
    ScoresResponse,
    SimulateResponse,
)
from app.services.battle_service import BattleService

router = APIRouter(prefix="/arenas", tags=["battle"])


def _get_service(db: AsyncSession = Depends(get_db)) -> BattleService:
    return BattleService(BattleRepository(db))


@router.post("/{arena_id}/simulate", response_model=SimulateResponse, status_code=200)
async def simulate_all(
    arena_id: int,
    current_user: User = Depends(get_current_user),
    service: BattleService = Depends(_get_service),
) -> SimulateResponse:
    return await service.simulate_all(arena_id, current_user.id)


@router.post("/{arena_id}/simulate/next-round", response_model=NextRoundResponse, status_code=200)
async def next_round(
    arena_id: int,
    current_user: User = Depends(get_current_user),
    service: BattleService = Depends(_get_service),
) -> NextRoundResponse:
    return await service.next_round(arena_id, current_user.id)


@router.get("/{arena_id}/scores", response_model=ScoresResponse, status_code=200)
async def get_scores(
    arena_id: int,
    current_user: User = Depends(get_current_user),
    service: BattleService = Depends(_get_service),
) -> ScoresResponse:
    return await service.get_scores(arena_id, current_user.id)


@router.get("/{arena_id}/rounds", response_model=RoundsHistoryResponse, status_code=200)
async def get_rounds(
    arena_id: int,
    current_user: User = Depends(get_current_user),
    service: BattleService = Depends(_get_service),
) -> RoundsHistoryResponse:
    return await service.get_rounds_history(arena_id)
