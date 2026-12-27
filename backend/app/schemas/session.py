"""Validated state for an active telephone role-play."""
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class CallPhase(StrEnum):
    PITCH = "pitch"
    QUESTIONING = "questioning"
    DECISION = "decision"
    DEBRIEF = "debrief"
    ENDED = "ended"


class EndingCode(StrEnum):
    CAUGHT_IT = "CAUGHT_IT"
    HALF_CAUGHT = "HALF_CAUGHT"
    SCAMMED = "SCAMMED"
    WALKED_AWAY = "WALKED_AWAY"


class ConversationTurn(BaseModel):
    model_config = ConfigDict(extra="forbid")
    speaker: str
    text: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))


class SessionState(BaseModel):
    model_config = ConfigDict(extra="forbid")
    call_sid: str
    caller_phone: str = ""
    phase: CallPhase = CallPhase.PITCH
    turns: int = 0
    flags: dict[str, bool] = Field(default_factory=dict)
    evidence: dict[str, str] = Field(default_factory=dict)
    broker_excuses: dict[str, str] = Field(default_factory=dict)
    asked_site_visit: bool = False
    agreed_to_pay: bool = False
    ending: EndingCode | None = None
    debrief_text: str | None = None
    sms_sent: bool = False
    history: list[ConversationTurn] = Field(default_factory=list)
    started_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    last_activity_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    metadata: dict[str, Any] = Field(default_factory=dict)

    @property
    def flags_caught(self) -> int:
        return sum(1 for caught in self.flags.values() if caught)

    def record_turn(self, speaker: str, text: str) -> None:
        self.turns += 1 if speaker == "caller" else 0
        self.history.append(ConversationTurn(speaker=speaker, text=text[:4000]))
        self.history = self.history[-16:]
        self.last_activity_at = datetime.now(timezone.utc)
        if speaker == "caller" and self.phase == CallPhase.PITCH:
            self.phase = CallPhase.QUESTIONING
