from datetime import datetime
from typing import Literal
from pydantic import BaseModel, ConfigDict, Field


class ArenaCreate(BaseModel):
    name: str = Field(min_length=1, max_length=100)


class ParticipantCreate(BaseModel):
    creature_id: int
    initial_x: int = Field(ge=0, le=4)
    initial_y: int = Field(ge=0, le=4)


class ParticipantResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    creature_id: int
    creature_name: str
    creature_type: str
    power: int
    health: int
    pos_x: int
    pos_y: int
    is_eliminated: bool


class ArenaResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str
    owner_id: int
    status: Literal["pending", "in_progress", "finished"]
    created_at: datetime


class ArenaDetailResponse(ArenaResponse):
    participants: list[ParticipantResponse]
    grid: list[list[str]]  # 5x5
