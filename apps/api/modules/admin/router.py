from datetime import datetime, timezone
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.deps import get_current_user
from modules.auth.models import User
from modules.tenders.models import Tender
from workers.tasks import run_tender_parser_pipeline

router = APIRouter(prefix="/admin/tenders", tags=["admin"])


# TODO(Phase 1 hardening): replace get_current_user with a require_platform_role("super_admin")
# guard once platform-level (non-tenant) roles are modeled — see architecture doc 9.2.


class PasteTenderRequest(BaseModel):
    title: str
    raw_text: str
    reference_no: str | None = None
    publishing_entity: str | None = None
    category: str | None = None


@router.post("", status_code=status.HTTP_201_CREATED)
async def paste_tender(
    payload: PasteTenderRequest,
    admin: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    tender = Tender(
        title=payload.title,
        raw_text=payload.raw_text,
        reference_no=payload.reference_no,
        publishing_entity=payload.publishing_entity,
        category=payload.category,
        status="draft",
        source_type="manual",
        created_by_admin=admin.id,
    )
    db.add(tender)
    await db.commit()
    await db.refresh(tender)
    return {"data": {"id": str(tender.id), "status": tender.status}}


@router.post("/{tender_id}/parse", status_code=status.HTTP_202_ACCEPTED)
async def parse_tender(tender_id: UUID, db: AsyncSession = Depends(get_db)):
    tender = await db.get(Tender, tender_id)
    if tender is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tender not found")

    task = run_tender_parser_pipeline.delay(str(tender_id))
    return {"data": {"task_id": task.id}}


@router.post("/{tender_id}/approve")
async def approve_tender(tender_id: UUID, db: AsyncSession = Depends(get_db)):
    tender = await db.get(Tender, tender_id)
    if tender is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tender not found")
    tender.status = "approved"
    await db.commit()
    return {"data": {"id": str(tender.id), "status": tender.status}}


@router.post("/{tender_id}/publish")
async def publish_tender(tender_id: UUID, db: AsyncSession = Depends(get_db)):
    tender = await db.get(Tender, tender_id)
    if tender is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Tender not found")
    if tender.status != "approved":
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Tender must be approved before publishing")
    tender.status = "published"
    tender.published_at = datetime.now(timezone.utc)
    await db.commit()
    return {"data": {"id": str(tender.id), "status": tender.status}}
