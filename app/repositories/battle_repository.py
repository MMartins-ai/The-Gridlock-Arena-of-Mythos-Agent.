import json
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.arena import Arena
from app.models.arena_participant import ArenaParticipant
from app.models.battle_round import BattleRound


class BattleRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def get_arena_with_participants(self, arena_id: int) -> Arena | None:
        result = await self._db.execute(
            select(Arena)
            .options(
                selectinload(Arena.participants).selectinload(ArenaParticipant.creature)
            )
            .where(Arena.id == arena_id)
        )
        return result.scalar_one_or_none()

    async def get_participants(self, arena_id: int) -> list[ArenaParticipant]:
        result = await self._db.execute(
            select(ArenaParticipant)
            .options(selectinload(ArenaParticipant.creature))
            .where(ArenaParticipant.arena_id == arena_id)
        )
        return list(result.scalars().all())

    async def create_round(
        self,
        arena_id: int,
        round_number: int,
        events: dict,
        board_state: list[list[str]],
    ) -> BattleRound:
        battle_round = BattleRound(
            arena_id=arena_id,
            round_number=round_number,
            events=json.dumps(events),
            board_state=json.dumps(board_state),
        )
        self._db.add(battle_round)
        await self._db.flush()
        return battle_round

    async def list_rounds(self, arena_id: int) -> list[BattleRound]:
        result = await self._db.execute(
            select(BattleRound)
            .where(BattleRound.arena_id == arena_id)
            .order_by(BattleRound.round_number.asc())
        )
        return list(result.scalars().all())

    async def update_participant(
        self,
        participant: ArenaParticipant,
        current_x: int,
        current_y: int,
        score: int,
        is_alive: bool,
    ) -> None:
        participant.current_x = current_x
        participant.current_y = current_y
        participant.score = score
        participant.is_alive = is_alive
        # changes are tracked by session; commit done by service

    async def update_arena_status(self, arena: Arena, new_status: str) -> None:
        arena.status = new_status

    async def commit(self) -> None:
        await self._db.commit()
