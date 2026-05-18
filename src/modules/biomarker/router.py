from datetime import date
from typing import Annotated, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.biomarkers import LONGEVITY_BIOMARKERS, BiomarkerReference
from src.db.models import BiomarkerEntry, User
from src.db.session import get_db
from src.modules.auth.router import get_current_user

router = APIRouter(prefix="/biomarkers", tags=["Biomarkers"])


# ── Schemas ──────────────────────────────────────────────────────────────────

class BiomarkerEntryCreate(BaseModel):
    biomarker_key: str
    value: float
    measured_on: date
    lab_name: Optional[str] = None
    notes: Optional[str] = None


class BiomarkerEntryResponse(BaseModel):
    id: int
    biomarker_key: str
    biomarker_name: str
    value: float
    unit: str
    measured_on: date
    lab_name: Optional[str]
    notes: Optional[str]
    status: str  # "optimal" | "above" | "below" | "unknown"

    model_config = {"from_attributes": True}


class BiomarkerCatalogItem(BaseModel):
    key: str
    name: str
    unit: str
    category: str
    evidence_level: str
    optimal_min: Optional[float]
    optimal_max: Optional[float]
    description: str
    source: str


# ── Helpers ───────────────────────────────────────────────────────────────────

def _evaluate_status(ref: BiomarkerReference, value: float) -> str:
    if ref.optimal_min is not None and value < ref.optimal_min:
        return "below"
    if ref.optimal_max is not None and value > ref.optimal_max:
        return "above"
    return "optimal"


def _entry_to_response(entry: BiomarkerEntry) -> BiomarkerEntryResponse:
    ref = LONGEVITY_BIOMARKERS.get(entry.biomarker_key)
    return BiomarkerEntryResponse(
        id=entry.id,
        biomarker_key=entry.biomarker_key,
        biomarker_name=ref.name if ref else entry.biomarker_key,
        value=entry.value,
        unit=entry.unit,
        measured_on=entry.measured_on,
        lab_name=entry.lab_name,
        notes=entry.notes,
        status=_evaluate_status(ref, entry.value) if ref else "unknown",
    )


# ── Endpoints ─────────────────────────────────────────────────────────────────

@router.get("/catalog", response_model=list[BiomarkerCatalogItem])
async def list_catalog():
    """Return all supported longevity biomarkers with their optimal ranges."""
    return [
        BiomarkerCatalogItem(
            key=key,
            name=ref.name,
            unit=ref.unit,
            category=ref.category.value,
            evidence_level=ref.evidence_level.value,
            optimal_min=ref.optimal_min,
            optimal_max=ref.optimal_max,
            description=ref.description,
            source=ref.source,
        )
        for key, ref in LONGEVITY_BIOMARKERS.items()
    ]


@router.post("", response_model=BiomarkerEntryResponse, status_code=status.HTTP_201_CREATED)
async def add_entry(
    body: BiomarkerEntryCreate,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Record a new biomarker measurement."""
    ref = LONGEVITY_BIOMARKERS.get(body.biomarker_key)
    if ref is None:
        raise HTTPException(
            status_code=400,
            detail=f"Unknown biomarker key '{body.biomarker_key}'. Check /biomarkers/catalog.",
        )

    entry = BiomarkerEntry(
        user_id=current_user.id,
        biomarker_key=body.biomarker_key,
        value=body.value,
        unit=ref.unit,
        measured_on=body.measured_on,
        lab_name=body.lab_name,
        notes=body.notes,
    )
    db.add(entry)
    await db.commit()
    await db.refresh(entry)
    return _entry_to_response(entry)


@router.get("", response_model=list[BiomarkerEntryResponse])
async def list_entries(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
    biomarker_key: Annotated[Optional[str], Query()] = None,
):
    """Return all recorded biomarker entries for the current user, optionally filtered by key."""
    stmt = (
        select(BiomarkerEntry)
        .where(BiomarkerEntry.user_id == current_user.id)
        .order_by(BiomarkerEntry.measured_on.desc())
    )
    if biomarker_key:
        stmt = stmt.where(BiomarkerEntry.biomarker_key == biomarker_key)

    result = await db.execute(stmt)
    return [_entry_to_response(e) for e in result.scalars().all()]


@router.get("/summary", response_model=list[BiomarkerEntryResponse])
async def latest_summary(
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    """Return the most recent entry for each biomarker — your current health snapshot."""
    result = await db.execute(
        select(BiomarkerEntry)
        .where(BiomarkerEntry.user_id == current_user.id)
        .order_by(BiomarkerEntry.measured_on.desc())
    )
    entries = result.scalars().all()
    seen: set[str] = set()
    latest: list[BiomarkerEntry] = []
    for entry in entries:
        if entry.biomarker_key not in seen:
            seen.add(entry.biomarker_key)
            latest.append(entry)
    return [_entry_to_response(e) for e in latest]


@router.delete("/{entry_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_entry(
    entry_id: int,
    current_user: Annotated[User, Depends(get_current_user)],
    db: Annotated[AsyncSession, Depends(get_db)],
):
    result = await db.execute(
        select(BiomarkerEntry).where(
            BiomarkerEntry.id == entry_id,
            BiomarkerEntry.user_id == current_user.id,
        )
    )
    entry = result.scalar_one_or_none()
    if entry is None:
        raise HTTPException(status_code=404, detail="Entry not found")
    await db.delete(entry)
    await db.commit()
