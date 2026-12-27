"""Insert synthetic dashboard calls for local UI demonstrations only."""
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from sqlalchemy import select

from app.config import settings
from app.db import SessionLocal
from app.models import Call, CallTurn, Ending, RedFlagRecord
from app.services.flag_service import RED_FLAG_CODES

SCENARIOS = [
    ("CAUGHT_IT", 4),
    ("CAUGHT_IT", 5),
    ("CAUGHT_IT", 8),
    ("HALF_CAUGHT", 2),
    ("HALF_CAUGHT", 3),
    ("HALF_CAUGHT", 2),
    ("SCAMMED", 0),
    ("SCAMMED", 1),
    ("WALKED_AWAY", 1),
    ("WALKED_AWAY", 0),
]


async def seed() -> None:
    if settings.is_production:
        raise SystemExit("Refusing to seed synthetic calls in production.")
    async with SessionLocal() as session:
        for index, (ending, caught_count) in enumerate(SCENARIOS, start=1):
            call_sid = f"CADEMO{index:028d}"
            existing = await session.scalar(select(Call).where(Call.call_sid == call_sid))
            if existing:
                continue
            call = Call(
                call_sid=call_sid,
                caller_phone="",
                turns=6 if ending == "HALF_CAUGHT" else 4,
                flags_caught=caught_count,
                ending=ending,
            )
            session.add(call)
            await session.flush()
            for code_index, code in enumerate(RED_FLAG_CODES):
                caught = code_index < caught_count
                session.add(
                    RedFlagRecord(
                        call_id=call.id,
                        code=code,
                        caught=caught,
                        evidence="Synthetic demonstration prompt" if caught else None,
                        broker_excuse="Synthetic Broker response" if caught else None,
                    )
                )
            session.add_all(
                [
                    CallTurn(
                        call_id=call.id,
                        turn_number=1,
                        speaker="caller",
                        text="Can I see the title and survey plan?",
                    ),
                    CallTurn(
                        call_id=call.id,
                        turn_number=1,
                        speaker="broker",
                        text="The documents are with my lawyer. We can sort that out today.",
                    ),
                ]
            )
            session.add(
                Ending(
                    call_id=call.id,
                    ending=ending,
                    debrief_text="Synthetic demonstration debrief. No real caller was involved.",
                    sms_sent=False,
                )
            )
        await session.commit()


if __name__ == "__main__":
    asyncio.run(seed())
