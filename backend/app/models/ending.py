"""One locked ending per call."""
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base


class Ending(Base):
    __tablename__ = "endings"
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    call_id: Mapped[int] = mapped_column(ForeignKey("calls.id", ondelete="CASCADE"), unique=True)
    ending: Mapped[str] = mapped_column(String(32), nullable=False, index=True)
    debrief_text: Mapped[str] = mapped_column(Text, default="", nullable=False)
    sms_sent: Mapped[bool] = mapped_column(default=False, nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    call = relationship("Call", back_populates="end_record")
