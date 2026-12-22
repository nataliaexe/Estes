from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import ensure_case_exists
from app.core.database import get_session
from app.models.material import Material
from app.schemas.material import MaterialCreate, MaterialResponse, MaterialUpdate

router = APIRouter(prefix="/materials", tags=["materials"])


@router.post("", response_model=MaterialResponse, status_code=201)
async def create_material(
    material_data: MaterialCreate,
    session: AsyncSession = Depends(get_session),
):
    await ensure_case_exists(session, material_data.case_id)
    material = Material(**material_data.model_dump())
    session.add(material)
    await session.commit()
    await session.refresh(material)
    return material


@router.get("/case/{case_id}", response_model=list[MaterialResponse])
async def list_materials_by_case(
    case_id: UUID,
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Material)
        .where(Material.case_id == case_id)
        .limit(limit)
        .offset(offset)
    )
    return result.scalars().all()


@router.get("/{material_id}", response_model=MaterialResponse)
async def get_material(
    material_id: UUID,
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Material).where(Material.id == material_id)
    )
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")
    return material


@router.put("/{material_id}", response_model=MaterialResponse)
async def update_material(
    material_id: UUID,
    material_data: MaterialUpdate,
    session: AsyncSession = Depends(get_session),
):
    result = await session.execute(
        select(Material).where(Material.id == material_id)
    )
    material = result.scalar_one_or_none()
    if not material:
        raise HTTPException(status_code=404, detail="Material not found")

    update_data = material_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(material, field, value)

    await session.commit()
    await session.refresh(material)
    return material
