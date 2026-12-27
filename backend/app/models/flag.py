"""Red flags identified during a call."""
from datetime import datetime, timezone

from sqlalchemy import Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class RedFlagRecord(Base):
    __tablename__ = "red_flags"
    __table_args__ = (UniqueConstraint("call_id", "code", name="uq_red_flags_call_code"),)
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    call_id: Mapped[int] = mapped_column(ForeignKey("calls.id", ondelete="CASCADE"), index=True)
    code: Mapped[str] = mapped_column(String(40), nullable=False)
    caught: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    evidence: Mapped[str | None] = mapped_column(Text)
    broker_excuse: Mapped[str | None] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    call = relationship("Call", back_populates="red_flags")
