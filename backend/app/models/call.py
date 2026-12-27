"""Call records."""
from datetime import datetime, timezone

from sqlalchemy import DateTime, Integer, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Call(Base):
    __tablename__ = "calls"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    call_sid: Mapped[str] = mapped_column(String(64), unique=True, index=True, nullable=False)
    caller_phone: Mapped[str] = mapped_column(String(32), default="", nullable=False)
    turns: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    flags_caught: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    ending: Mapped[str | None] = mapped_column(String(32), index=True)
    duration_ms: Mapped[int | None] = mapped_column(Integer)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    call_turns = relationship("CallTurn", back_populates="call", cascade="all, delete-orphan")
    red_flags = relationship("RedFlagRecord", back_populates="call", cascade="all, delete-orphan")
    end_record = relationship("Ending", back_populates="call", uselist=False)
