import uuid
from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Numeric, String, Text, func
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column

from core.database import Base


class Tender(Base):
    """Platform-owned entity — visible (read-only) to all tenant companies
    once status='published'. NOT scoped by company_id.
    """

    __tablename__ = "tenders"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    reference_no: Mapped[str | None] = mapped_column(String(100))
    publishing_entity: Mapped[str | None] = mapped_column(String(255))
    category: Mapped[str | None] = mapped_column(String(100))
    status: Mapped[str] = mapped_column(String(20), default="draft")  # draft|approved|published
    source_type: Mapped[str] = mapped_column(String(20), default="manual")  # manual|pdf|crawler|api
    submission_deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    clarification_deadline: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    site_visit_date: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    raw_text: Mapped[str] = mapped_column(Text, nullable=False)
    created_by_admin: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"))
    published_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class TenderMetadata(Base):
    __tablename__ = "tender_metadata"

    tender_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenders.id"), primary_key=True)
    procuring_entity: Mapped[str | None] = mapped_column(String(255))
    tender_value_estimate: Mapped[float | None] = mapped_column(Numeric(18, 2))
    procurement_method: Mapped[str | None] = mapped_column(String(100))
    location: Mapped[str | None] = mapped_column(String(255))
    sector: Mapped[str | None] = mapped_column(String(100))
    currency: Mapped[str | None] = mapped_column(String(10), default="BDT")


class TenderSummary(Base):
    __tablename__ = "tender_summaries"

    tender_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("tenders.id"), primary_key=True)
    summary_text: Mapped[str] = mapped_column(Text, nullable=False)
    generated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    model_version: Mapped[str | None] = mapped_column(String(50))
