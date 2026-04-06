from fastapi import HTTPException, status

from app.models.creature import Creature
from app.repositories.creature_repository import CreatureRepository
from app.schemas.creature import CreatureCreate, CreatureListResponse, CreatureUpdate


class CreatureService:
    def __init__(self, repo: CreatureRepository) -> None:
        self._repo = repo

    async def create(self, data: CreatureCreate, owner_id: int) -> Creature:
        return await self._repo.create(data, owner_id)

    async def list_by_owner(
        self,
        owner_id: int,
        page: int = 1,
        page_size: int = 20,
        creature_type: str | None = None,
    ) -> CreatureListResponse:
        from app.schemas.creature import CreatureResponse
        items, total = await self._repo.list_by_owner(owner_id, page, page_size, creature_type)
        return CreatureListResponse(
            items=[CreatureResponse.model_validate(c) for c in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get(self, creature_id: int, owner_id: int) -> Creature:
        creature = await self._repo.get_by_id(creature_id)
        if creature is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Criatura não encontrada",
            )
        if creature.owner_id != owner_id:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Acesso proibido",
            )
        return creature

    async def update(self, creature_id: int, data: CreatureUpdate, owner_id: int) -> Creature:
        creature = await self.get(creature_id, owner_id)
        return await self._repo.update(creature, data)

    async def delete(self, creature_id: int, owner_id: int) -> None:
        creature = await self.get(creature_id, owner_id)
        await self._repo.delete(creature)
