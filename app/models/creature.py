from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy import DateTime, ForeignKey, Index, Integer, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.arena_participant import ArenaParticipant


CREATURE_TYPES = ("Dragon", "Goblin", "Ogre", "Troll", "Wizard")


class Creature(Base):
    __tablename__ = "creatures"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    creature_type: Mapped[str] = mapped_column(String(20), nullable=False)
    power: Mapped[int] = mapped_column(Integer, nullable=False)
    health: Mapped[int] = mapped_column(Integer, nullable=False)
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=func.now()
    )

    owner: Mapped["User"] = relationship("User", back_populates="creatures")
    arena_participants: Mapped[list["ArenaParticipant"]] = relationship(
        "ArenaParticipant", back_populates="creature", cascade="all, delete-orphan"
    )

    __table_args__ = (Index("idx_creatures_owner", "owner_id"),)
