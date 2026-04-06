from typing import TYPE_CHECKING, Any
from sqlalchemy import Boolean, ForeignKey, Index, Integer, UniqueConstraint
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Text

from app.database import Base

if TYPE_CHECKING:
    from app.models.arena import Arena
    from app.models.creature import Creature


class ArenaParticipant(Base):
    __tablename__ = "arena_participants"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    arena_id: Mapped[int] = mapped_column(
        ForeignKey("arenas.id", ondelete="CASCADE"), nullable=False
    )
    creature_id: Mapped[int] = mapped_column(
        ForeignKey("creatures.id", ondelete="CASCADE"), nullable=False
    )
    current_x: Mapped[int] = mapped_column(Integer, nullable=False)
    current_y: Mapped[int] = mapped_column(Integer, nullable=False)
    score: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    is_alive: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)

    arena: Mapped["Arena"] = relationship("Arena", back_populates="participants")
    creature: Mapped["Creature"] = relationship("Creature", back_populates="arena_participants")

    __table_args__ = (
        UniqueConstraint("arena_id", "creature_id", name="uq_participant"),
        Index("idx_participants_arena", "arena_id"),
    )
