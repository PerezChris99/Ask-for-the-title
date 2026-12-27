"""Authenticated call logs, endings and aggregate dashboard metrics."""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.orm import selectinload

from app.db import SessionLocal
from app.models import Call, Ending, RedFlagRecord
from app.routes.auth import require_dashboard_user

router = APIRouter(prefix="/api", tags=["dashboard"], dependencies=[Depends(require_dashboard_user)])


def _mask_phone(phone: str | None) -> str:
    return f"***{phone[-4:]}" if phone else ""


@router.get("/calls")
async def list_calls(page: int = Query(1, ge=1), limit: int = Query(20, ge=1, le=100)):
    async with SessionLocal() as session:
        total = await session.scalar(select(func.count()).select_from(Call)) or 0
        records = (
            await session.scalars(
                select(Call).order_by(Call.created_at.desc()).offset((page - 1) * limit).limit(limit)
            )
        ).all()
        return {
            "items": [
                {
                    "id": call.id,
                    "call_sid": call.call_sid,
                    "caller_phone": _mask_phone(call.caller_phone),
                    "turns": call.turns,
                    "flags_caught": call.flags_caught,
                    "ending": call.ending,
                    "created_at": call.created_at.isoformat(),
                }
                for call in records
            ],
            "page": page,
            "limit": limit,
            "total": total,
            "pages": (total + limit - 1) // limit,
        }


@router.get("/calls/{call_id}")
async def get_call(call_id: int):
    async with SessionLocal() as session:
        call = await session.scalar(
            select(Call).where(Call.id == call_id).options(
                selectinload(Call.call_turns),
                selectinload(Call.red_flags),
                selectinload(Call.end_record),
            )
        )
        if call is None:
            raise HTTPException(status_code=404, detail="Call not found")
        return {
            "id": call.id,
            "call_sid": call.call_sid,
            "caller_phone": _mask_phone(call.caller_phone),
            "turns": call.turns,
            "flags_caught": call.flags_caught,
            "ending": call.ending,
            "created_at": call.created_at.isoformat(),
            "conversation": [
                {
                    "turn_number": turn.turn_number,
                    "speaker": turn.speaker,
                    "text": turn.text,
                    "created_at": turn.created_at.isoformat(),
                }
                for turn in sorted(call.call_turns, key=lambda item: (item.turn_number, item.id))
            ],
            "red_flags": [
                {
                    "code": flag.code,
                    "caught": flag.caught,
                    "evidence": flag.evidence,
                    "broker_excuse": flag.broker_excuse,
                }
                for flag in call.red_flags
            ],
            "debrief": call.end_record.debrief_text if call.end_record else None,
        }


@router.get("/endings")
async def ending_distribution():
    async with SessionLocal() as session:
        rows = (
            await session.execute(
                select(Ending.ending, func.count(Ending.id)).group_by(Ending.ending).order_by(Ending.ending)
            )
        ).all()
        return {"items": [{"ending": name, "count": count} for name, count in rows]}


@router.get("/dashboard/summary")
async def dashboard_summary():
    async with SessionLocal() as session:
        total_calls = await session.scalar(select(func.count()).select_from(Call)) or 0
        ended_calls = await session.scalar(select(func.count()).select_from(Ending)) or 0
        caught_total = await session.scalar(select(func.coalesce(func.sum(Call.flags_caught), 0))) or 0
        total_flags = await session.scalar(select(func.count()).select_from(RedFlagRecord)) or 0
        missed_rows = (
            await session.execute(
                select(RedFlagRecord.code, func.count(RedFlagRecord.id))
                .where(RedFlagRecord.caught.is_(False))
                .group_by(RedFlagRecord.code)
                .order_by(func.count(RedFlagRecord.id).desc())
                .limit(5)
            )
        ).all()
        ending_rows = (
            await session.execute(
                select(Ending.ending, func.count(Ending.id)).group_by(Ending.ending)
            )
        ).all()
        return {
            "total_calls": total_calls,
            "ended_calls": ended_calls,
            "flags_caught": int(caught_total),
            "flag_rows": total_flags,
            "ending_distribution": {name: count for name, count in ending_rows},
            "top_missed_flags": [{"code": code, "count": count} for code, count in missed_rows],
        }
