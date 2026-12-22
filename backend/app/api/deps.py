from uuid import UUID

from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.case import Case


async def ensure_case_exists(session: AsyncSession, case_id: UUID) -> None:
    """Retorna 404 em vez de violar a chave estrangeira (500)."""
    result = await session.execute(select(Case.id).where(Case.id == case_id))
    if result.scalar_one_or_none() is None:
        raise HTTPException(status_code=404, detail="Case not found")
