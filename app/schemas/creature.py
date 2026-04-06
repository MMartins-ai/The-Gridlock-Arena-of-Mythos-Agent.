from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


CREATURE_TYPES = Literal["Dragon", "Goblin", "Ogre", "Troll", "Wizard"]


class CreatureCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    creature_type: CREATURE_TYPES
    power: int = Field(ge=1, le=100)
    health: int = Field(ge=1, le=500)


class CreatureUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=100)
    power: int | None = Field(default=None, ge=1, le=100)
    health: int | None = Field(default=None, ge=1, le=500)


class CreatureResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    creature_type: str
    power: int
    health: int
    owner_id: int
    created_at: datetime


class CreatureListResponse(BaseModel):
    items: list[CreatureResponse]
    total: int
    page: int
    page_size: int
