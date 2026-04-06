from sqlalchemy import func, select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.arena import Arena
from app.models.arena_participant import ArenaParticipant
from app.models.creature import Creature


class ArenaRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(self, name: str, owner_id: int) -> Arena:
        arena = Arena(name=name, owner_id=owner_id, status="pending")
        self._db.add(arena)
        await self._db.commit()
        await self._db.refresh(arena)
        return arena

    async def get_by_id(self, arena_id: int) -> Arena | None:
        result = await self._db.execute(
            select(Arena)
            .options(
                selectinload(Arena.participants).selectinload(ArenaParticipant.creature)
            )
            .where(Arena.id == arena_id)
        )
        return result.scalar_one_or_none()

    async def get_by_id_simple(self, arena_id: int) -> Arena | None:
        result = await self._db.execute(select(Arena).where(Arena.id == arena_id))
        return result.scalar_one_or_none()

    async def list_by_owner(
        self, owner_id: int, page: int = 1, page_size: int = 20
    ) -> tuple[list[Arena], int]:
        q = select(Arena).where(Arena.owner_id == owner_id)
        total = (await self._db.execute(select(func.count()).select_from(q.subquery()))).scalar_one()
        q = q.order_by(Arena.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
        items = list((await self._db.execute(q)).scalars().all())
        return items, total

    async def add_participant(
        self,
        arena_id: int,
        creature_id: int,
        initial_x: int,
        initial_y: int,
    ) -> ArenaParticipant:
        participant = ArenaParticipant(
            arena_id=arena_id,
            creature_id=creature_id,
            current_x=initial_x,
            current_y=initial_y,
            score=0,
            is_alive=True,
        )
        self._db.add(participant)
        await self._db.commit()
        await self._db.refresh(participant)
        # Eagerly load creature
        result = await self._db.execute(
            select(ArenaParticipant)
            .options(selectinload(ArenaParticipant.creature))
            .where(ArenaParticipant.id == participant.id)
        )
        return result.scalar_one()

    async def update_status(self, arena: Arena, new_status: str) -> Arena:
        arena.status = new_status
        await self._db.commit()
        await self._db.refresh(arena)
        return arena

    async def get_participants(self, arena_id: int) -> list[ArenaParticipant]:
        result = await self._db.execute(
            select(ArenaParticipant)
            .options(selectinload(ArenaParticipant.creature))
            .where(ArenaParticipant.arena_id == arena_id)
        )
        return list(result.scalars().all())
