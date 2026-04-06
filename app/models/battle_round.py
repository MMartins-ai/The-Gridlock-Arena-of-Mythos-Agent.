from datetime import datetime
from typing import Any, TYPE_CHECKING
from sqlalchemy import DateTime, ForeignKey, Index, Integer, func
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Text

from app.database import Base

if TYPE_CHECKING:
    from app.models.arena import Arena


class BattleRound(Base):
    __tablename__ = "battle_rounds"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    arena_id: Mapped[int] = mapped_column(
        ForeignKey("arenas.id", ondelete="CASCADE"), nullable=False
    )
    round_number: Mapped[int] = mapped_column(Integer, nullable=False)
    events: Mapped[str] = mapped_column(Text, nullable=False)  # JSON stored as text
    board_state: Mapped[str] = mapped_column(Text, nullable=False)  # JSON stored as text
    created_at: Mapped[datetime] = mapped_column(
        DateTime, nullable=False, default=func.now()
    )

    arena: Mapped["Arena"] = relationship("Arena", back_populates="rounds")

    __table_args__ = (Index("idx_rounds_arena", "arena_id"),)
