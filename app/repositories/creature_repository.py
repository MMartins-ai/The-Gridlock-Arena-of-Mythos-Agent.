from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.creature import Creature
from app.schemas.creature import CreatureCreate, CreatureUpdate


class CreatureRepository:
    def __init__(self, db: AsyncSession) -> None:
        self._db = db

    async def create(self, data: CreatureCreate, owner_id: int) -> Creature:
        creature = Creature(
            name=data.name,
            creature_type=data.creature_type,
            power=data.power,
            health=data.health,
            owner_id=owner_id,
        )
        self._db.add(creature)
        await self._db.commit()
        await self._db.refresh(creature)
        return creature

    async def get_by_id(self, creature_id: int) -> Creature | None:
        result = await self._db.execute(
            select(Creature).where(Creature.id == creature_id)
        )
        return result.scalar_one_or_none()

    async def list_by_owner(
        self,
        owner_id: int,
        page: int = 1,
        page_size: int = 20,
        creature_type: str | None = None,
    ) -> tuple[list[Creature], int]:
        q = select(Creature).where(Creature.owner_id == owner_id)
        if creature_type:
            q = q.where(Creature.creature_type == creature_type)
        count_q = select(func.count()).select_from(q.subquery())
        total = (await self._db.execute(count_q)).scalar_one()
        q = q.order_by(Creature.created_at.asc()).offset((page - 1) * page_size).limit(page_size)
        items = list((await self._db.execute(q)).scalars().all())
        return items, total

    async def update(self, creature: Creature, data: CreatureUpdate) -> Creature:
        if data.name is not None:
            creature.name = data.name
        if data.power is not None:
            creature.power = data.power
        if data.health is not None:
            creature.health = data.health
        await self._db.commit()
        await self._db.refresh(creature)
        return creature

    async def delete(self, creature: Creature) -> None:
        await self._db.delete(creature)
        await self._db.commit()
