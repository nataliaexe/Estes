from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import ensure_case_exists
from app.core.database import get_session
from app.models.protocol import Protocol
from app.schemas.protocol import ProtocolCreate, ProtocolResponse, ProtocolUpdate

router = APIRouter(prefix="/protocols", tags=["protocols"])


@router.post("", response_model=ProtocolResponse, status_code=201)
async def create_protocol(
    protocol_data: ProtocolCreate,
    session: AsyncSession = Depends(get_session),
):
    await ensure_case_exists(session, protocol_data.case_id)
    protocol = Protocol(**protocol_data.model_dump())
    session.add(protocol)
    await session.commit()
    await session.refresh(protocol)
    return protocol


@router.get("/case/{case_id}", response_model=list[ProtocolResponse])
async def list_protocols_by_case(
    case_id: UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Protocol)
        .where(Protocol.case_id == case_id)
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all()


@router.get("/{protocol_id}", response_model=ProtocolResponse)
async def get_protocol(
    protocol_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Protocol).where(Protocol.id == protocol_id)
    )
    protocol = result.scalar_one_or_none()
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")
    return protocol


@router.put("/{protocol_id}", response_model=ProtocolResponse)
async def update_protocol(
    protocol_id: UUID,
    protocol_data: ProtocolUpdate,
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Protocol).where(Protocol.id == protocol_id)
    )
    protocol = result.scalar_one_or_none()
    if not protocol:
        raise HTTPException(status_code=404, detail="Protocol not found")

    update_data = protocol_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(protocol, field, value)

    await session.commit()
    await session.refresh(protocol)
    return protocol
