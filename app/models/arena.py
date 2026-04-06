from datetime import datetime
from typing import TYPE_CHECKING
from sqlalchemy import DateTime, Enum, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base

if TYPE_CHECKING:
    from app.models.user import User
    from app.models.arena_participant import ArenaParticipant
    from app.models.battle_round import BattleRound


ArenaStatus = Enum("pending", "in_progress", "finished", name="arena_status")


class Arena(Base):
    __tablename__ = "arenas"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    status: Mapped[str] = mapped_column(
        Enum("pending", "in_progress", "finished", name="arena_status_enum"),
        nullable=False,
        default="pending",
    )
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=func.now()
    )

    owner: Mapped["User"] = relationship("User", back_populates="arenas")
    participants: Mapped[list["ArenaParticipant"]] = relationship(
        "ArenaParticipant", back_populates="arena", cascade="all, delete-orphan"
    )
    rounds: Mapped[list["BattleRound"]] = relationship(
        "BattleRound", back_populates="arena", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("idx_arenas_owner", "owner_id"),
        Index("idx_arenas_status", "status"),
    )
