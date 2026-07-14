from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.deps import get_current_user
from modules.tenders.models import Tender
from modules.tenders.schemas import TenderDetail, TenderListItem

router = APIRouter(prefix="/tenders", tags=["tenders"])


@router.get("", response_model=list[TenderListItem])
async def list_tenders(
    q: str | None = Query(default=None, description="Keyword search over title"),
    category: str | None = None,
    limit: int = Query(default=20, le=100),
    _user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # NOTE: this is a plain keyword filter for the first cut. Semantic search
    # (pgvector similarity against the `embeddings` table) is added once the
    # AI Layer's embedding pipeline is wired — see architecture doc section 4.4.
    stmt = select(Tender).where(Tender.status == "published")
    if q:
        stmt = stmt.where(Tender.title.ilike(f"%{q}%"))
    if category:
        stmt = stmt.where(Tender.category == category)
    stmt = stmt.order_by(Tender.submission_deadline.asc().nulls_last()).limit(limit)

    result = await db.execute(stmt)
    return result.scalars().all()


@router.get("/{tender_id}", response_model=TenderDetail)
async def get_tender(
    tender_id: UUID,
    _user=Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    tender = await db.get(Tender, tender_id)
    if tender is None or tender.status != "published":
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tender not found")
    return tender
