from uuid import UUID

from pydantic import BaseModel, EmailStr


class CompanyCreateRequest(BaseModel):
    name: str
    trade_license_no: str | None = None
    bin: str | None = None
    vat_no: str | None = None
    tin: str | None = None
    industry: str | None = None


class CompanyOut(BaseModel):
    id: UUID
    name: str
    status: str

    class Config:
        from_attributes = True


class MemberInviteRequest(BaseModel):
    email: EmailStr
    role: str  # one of SYSTEM_ROLES, e.g. "tender_manager"
