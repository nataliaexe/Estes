from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import ensure_case_exists
from app.core.database import get_session
from app.models.hypothesis import Hypothesis
from app.schemas.hypothesis import HypothesisCreate, HypothesisResponse, HypothesisUpdate

router = APIRouter(prefix="/hypotheses", tags=["hypotheses"])


@router.post("", response_model=HypothesisResponse, status_code=201)
async def create_hypothesis(
    hypothesis_data: HypothesisCreate,
    session: AsyncSession = Depends(get_session),
):
    await ensure_case_exists(session, hypothesis_data.case_id)
    hypothesis = Hypothesis(**hypothesis_data.model_dump())
    session.add(hypothesis)
    await session.commit()
    await session.refresh(hypothesis)
    return hypothesis


@router.get("/case/{case_id}", response_model=list[HypothesisResponse])
async def list_hypotheses_by_case(
    case_id: UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Hypothesis)
        .where(Hypothesis.case_id == case_id)
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all()


@router.get("/{hypothesis_id}", response_model=HypothesisResponse)
async def get_hypothesis(
    hypothesis_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Hypothesis).where(Hypothesis.id == hypothesis_id)
    )
    hypothesis = result.scalar_one_or_none()
    if not hypothesis:
        raise HTTPException(status_code=404, detail="Hypothesis not found")
    return hypothesis


@router.put("/{hypothesis_id}", response_model=HypothesisResponse)
async def update_hypothesis(
    hypothesis_id: UUID,
    hypothesis_data: HypothesisUpdate,
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Hypothesis).where(Hypothesis.id == hypothesis_id)
    )
    hypothesis = result.scalar_one_or_none()
    if not hypothesis:
        raise HTTPException(status_code=404, detail="Hypothesis not found")

    update_data = hypothesis_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(hypothesis, field, value)

    await session.commit()
    await session.refresh(hypothesis)
    return hypothesis
