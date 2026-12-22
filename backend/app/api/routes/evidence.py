from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import ensure_case_exists
from app.core.database import get_session
from app.models.evidence import Evidence
from app.schemas.evidence import EvidenceCreate, EvidenceResponse, EvidenceUpdate

router = APIRouter(prefix="/evidence", tags=["evidence"])


@router.post("", response_model=EvidenceResponse, status_code=201)
async def create_evidence(
    evidence_data: EvidenceCreate,
    session: AsyncSession = Depends(get_session),
):
    await ensure_case_exists(session, evidence_data.case_id)
    evidence = Evidence(**evidence_data.model_dump())
    session.add(evidence)
    await session.commit()
    await session.refresh(evidence)
    return evidence


@router.get("/case/{case_id}", response_model=list[EvidenceResponse])
async def list_evidence_by_case(
    case_id: UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Evidence)
        .where(Evidence.case_id == case_id)
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all()


@router.get("/{evidence_id}", response_model=EvidenceResponse)
async def get_evidence(
    evidence_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Evidence).where(Evidence.id == evidence_id)
    )
    evidence = result.scalar_one_or_none()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")
    return evidence


@router.put("/{evidence_id}", response_model=EvidenceResponse)
async def update_evidence(
    evidence_id: UUID,
    evidence_data: EvidenceUpdate,
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Evidence).where(Evidence.id == evidence_id)
    )
    evidence = result.scalar_one_or_none()
    if not evidence:
        raise HTTPException(status_code=404, detail="Evidence not found")

    update_data = evidence_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(evidence, field, value)

    await session.commit()
    await session.refresh(evidence)
    return evidence
