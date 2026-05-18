from datetime import date
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.tracking import PreventionCategory, Sex, get_due_checks
from src.db.models import PreventiveCheckLog, User
from src.db.session import get_db
from src.modules.auth.router import get_current_user

router = APIRouter(prefix="/tracking", tags=["Tracking"])


# ── Schemas ──────────────────────────────────────────────────────────────────

class DueReminderResponse(BaseModel):
    check_name: str
    category: str
    description: str
    source: str
    last_done: Optional[date]
    due_date: date
    overdue: bool
    urgency: str  # "overdue" | "soon" | "routine"


class LogCheckRequest(BaseModel):
    check_name: str
    done_on: date
    notes: Optional[str] = None


class LogCheckResponse(BaseModel):
    id: int
    check_name: str
    done_on: date
    notes: Optional[str]

    model_config = {"from_attributes": True}


# ── Helpers ───────────────────────────────────────────────────────────────────

def _resolve_sex(user: User) -> Sex:
    mapping = {"male": Sex.MALE, "female": Sex.FEMALE}
    return mapping.get(user.sex or "", Sex.OTHER)


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/due", response_model=list[DueReminderResponse])
async def get_due_reminders(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """
    Return personalized preventive care reminders for the current user.
    Requires date_of_birth and sex to be set on the profile.
    """
    if current_user.age is None:
        raise HTTPException(
            status_code=400,
            detail="Set your date_of_birth in your profile to get personalized reminders.",
        )

    result = await db.execute(
        select(PreventiveCheckLog)
        .where(PreventiveCheckLog.user_id == current_user.id)
        .order_by(PreventiveCheckLog.done_on.desc())
    )
    logs = result.scalars().all()

    # Build last_done_map: keep only the most recent log per check
    last_done_map: dict[str, date] = {}
    for log in logs:
        if log.check_name not in last_done_map:
            last_done_map[log.check_name] = log.done_on

    reminders = get_due_checks(
        age=current_user.age,
        sex=_resolve_sex(current_user),
        last_done_map=last_done_map,
    )

    return [
        DueReminderResponse(
            check_name=r.check.name,
            category=r.check.category.value,
            description=r.check.description,
            source=r.check.source,
            last_done=r.last_done,
            due_date=r.due_date,
            overdue=r.overdue,
            urgency=r.urgency,
        )
        for r in reminders
    ]


@router.post("/log", response_model=LogCheckResponse, status_code=status.HTTP_201_CREATED)
async def log_completed_check(
    body: LogCheckRequest,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Mark a preventive check as completed."""
    log = PreventiveCheckLog(
        user_id=current_user.id,
        check_name=body.check_name,
        done_on=body.done_on,
        notes=body.notes,
    )
    db.add(log)
    await db.commit()
    await db.refresh(log)
    return log


@router.get("/history", response_model=list[LogCheckResponse])
async def get_check_history(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Return the full log of completed preventive checks."""
    result = await db.execute(
        select(PreventiveCheckLog)
        .where(PreventiveCheckLog.user_id == current_user.id)
        .order_by(PreventiveCheckLog.done_on.desc())
    )
    return result.scalars().all()


@router.delete("/log/{log_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_log_entry(
    log_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(PreventiveCheckLog).where(
            PreventiveCheckLog.id == log_id,
            PreventiveCheckLog.user_id == current_user.id,
        )
    )
    log = result.scalar_one_or_none()
    if log is None:
        raise HTTPException(status_code=404, detail="Log entry not found")
    await db.delete(log)
    await db.commit()
