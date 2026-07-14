from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.deps import AuthContext, get_current_user, require_role
from modules.auth.models import User
from modules.companies.models import Company, CompanyUser, Role
from modules.companies.schemas import CompanyCreateRequest, CompanyOut, MemberInviteRequest

router = APIRouter(prefix="/companies", tags=["companies"])


@router.post("", response_model=CompanyOut, status_code=status.HTTP_201_CREATED)
async def create_company(
    payload: CompanyCreateRequest,
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Creating a company automatically makes the creator its company_admin.
    This is the only place a CompanyUser row is created without an existing
    admin performing the invite — every other membership grant requires
    require_role('company_admin') on the inviting request.
    """
    company = Company(
        name=payload.name,
        trade_license_no=payload.trade_license_no,
        bin=payload.bin,
        vat_no=payload.vat_no,
        tin=payload.tin,
        industry=payload.industry,
    )
    db.add(company)
    await db.flush()

    admin_role = await db.execute(select(Role).where(Role.name == "company_admin"))
    role = admin_role.scalar_one_or_none()
    if role is None:
        raise HTTPException(status.HTTP_500_INTERNAL_SERVER_ERROR, "Roles not seeded — run migrations")

    membership = CompanyUser(company_id=company.id, user_id=user.id, role_id=role.id, status="active")
    db.add(membership)
    await db.commit()
    await db.refresh(company)
    return company


@router.post("/{company_id}/members/invite", status_code=status.HTTP_201_CREATED)
async def invite_member(
    company_id: str,
    payload: MemberInviteRequest,
    ctx: AuthContext = Depends(require_role("company_admin")),
    db: AsyncSession = Depends(get_db),
):
    # ctx.company_id is re-derived from the verified X-Company-Id + membership
    # lookup in require_role/get_company_context — it is safe to trust here,
    # unlike a company_id that might appear in the request body/path.
    result = await db.execute(select(User).where(User.email == payload.email))
    invited_user = result.scalar_one_or_none()
    if invited_user is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "No user with that email — ask them to register first")

    role_result = await db.execute(select(Role).where(Role.name == payload.role))
    role = role_result.scalar_one_or_none()
    if role is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, f"Unknown role '{payload.role}'")

    membership = CompanyUser(
        company_id=ctx.company_id,
        user_id=invited_user.id,
        role_id=role.id,
        status="invited",
    )
    db.add(membership)
    await db.commit()
    return {"data": {"invited": payload.email, "role": payload.role}}
