from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class TenderListItem(BaseModel):
    id: UUID
    title: str
    category: str | None
    submission_deadline: datetime | None
    status: str

    class Config:
        from_attributes = True


class TenderDetail(TenderListItem):
    reference_no: str | None
    publishing_entity: str | None
    raw_text: str

    class Config:
        from_attributes = True
