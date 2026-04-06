from fastapi import HTTPException, status

from app.models.arena import Arena
from app.models.arena_participant import ArenaParticipant
from app.repositories.arena_repository import ArenaRepository
from app.repositories.creature_repository import CreatureRepository
from app.schemas.arena import (
    ArenaCreate,
    ArenaDetailResponse,
    ArenaResponse,
    ParticipantCreate,
    ParticipantResponse,
)

GRID_SIZE = 5


class ArenaService:
    def __init__(self, arena_repo: ArenaRepository, creature_repo: CreatureRepository) -> None:
        self._arena_repo = arena_repo
        self._creature_repo = creature_repo

    async def create_arena(self, data: ArenaCreate, owner_id: int) -> Arena:
        return await self._arena_repo.create(data.name, owner_id)

    async def list_arenas(
        self, owner_id: int, page: int = 1, page_size: int = 20
    ) -> dict:
        items, total = await self._arena_repo.list_by_owner(owner_id, page, page_size)
        return {
            "items": [ArenaResponse.model_validate(a) for a in items],
            "total": total,
            "page": page,
            "page_size": page_size,
        }

    async def get_arena(self, arena_id: int, owner_id: int) -> ArenaDetailResponse:
        arena = await self._arena_repo.get_by_id(arena_id)
        if arena is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Arena não encontrada",
            )
        if arena.owner_id != owner_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso proibido",
            )
        grid = self.build_grid(arena.participants)
        participant_responses = [
            self._to_participant_response(p) for p in arena.participants
        ]
        return ArenaDetailResponse(
            id=arena.id,
            name=arena.name,
            owner_id=arena.owner_id,
            status=arena.status,
            created_at=arena.created_at,
            participants=participant_responses,
            grid=grid,
        )

    async def add_participant(
        self, arena_id: int, data: ParticipantCreate, owner_id: int
    ) -> ParticipantResponse:
        arena = await self._arena_repo.get_by_id(arena_id)
        if arena is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Arena não encontrada",
            )
        if arena.owner_id != owner_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso proibido",
            )
        if arena.status != "pending":
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Arena já finalizada — não é possível adicionar participantes",
            )
        # Check creature exists and belongs to owner
        creature = await self._creature_repo.get_by_id(data.creature_id)
        if creature is None or creature.owner_id != owner_id:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Arena ou criatura não encontrada",
            )
        # Check duplicate creature in arena
        for p in arena.participants:
            if p.creature_id == data.creature_id:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Criatura já adicionada",
                )
            if p.current_x == data.initial_x and p.current_y == data.initial_y:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Posição já ocupada",
                )
        participant = await self._arena_repo.add_participant(
            arena_id, data.creature_id, data.initial_x, data.initial_y
        )
        return self._to_participant_response(participant)

    @staticmethod
    def build_grid(participants: list[ArenaParticipant]) -> list[list[str]]:
        grid: list[list[str]] = [["" for _ in range(GRID_SIZE)] for _ in range(GRID_SIZE)]
        for p in participants:
            if p.is_alive:
                grid[p.current_y][p.current_x] = p.creature.name
        return grid

    @staticmethod
    def _to_participant_response(p: ArenaParticipant) -> ParticipantResponse:
        return ParticipantResponse(
            id=p.id,
            creature_id=p.creature_id,
            creature_name=p.creature.name,
            creature_type=p.creature.creature_type,
            power=p.creature.power,
            health=p.creature.health,
            pos_x=p.current_x,
            pos_y=p.current_y,
            is_eliminated=not p.is_alive,
        )
