from uuid import UUID

from fastapi import Depends, Header, HTTPException, status
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from core.security import decode_token
from modules.auth.models import User
from modules.companies.models import CompanyUser, Role


class AuthContext:
    """Everything a request handler needs to know about who is asking
    and, if applicable, on behalf of which tenant.
    """

    def __init__(self, user: User, company_id: UUID | None, role_name: str | None):
        self.user = user
        self.company_id = company_id
        self.role_name = role_name


async def get_current_user(
    authorization: str = Header(default=""),
    db: AsyncSession = Depends(get_db),
) -> User:
    if not authorization.startswith("Bearer "):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Missing bearer token")
    token = authorization.removeprefix("Bearer ").strip()
    try:
        payload = decode_token(token)
    except JWTError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid or expired token")

    if payload.get("type") != "access":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Wrong token type")

    user = await db.get(User, UUID(payload["sub"]))
    if user is None or user.status != "active":
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "User not found or inactive")
    return user


async def get_company_context(
    x_company_id: UUID = Header(..., alias="X-Company-Id"),
    user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> AuthContext:
    """Resolves the caller's role for the requested company by looking up
    the CompanyUser membership row — NEVER trusts a company_id supplied
    in a request body for authorization purposes. This is the single
    choke point every tenant-scoped route must depend on.
    """
    stmt = (
        select(CompanyUser, Role.name)
        .join(Role, Role.id == CompanyUser.role_id)
        .where(
            CompanyUser.company_id == x_company_id,
            CompanyUser.user_id == user.id,
            CompanyUser.status == "active",
        )
    )
    result = await db.execute(stmt)
    row = result.first()
    if row is None:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            "You are not an active member of this company",
        )
    _, role_name = row
    return AuthContext(user=user, company_id=x_company_id, role_name=role_name)


def require_role(*allowed_roles: str):
    """Route-level guard, e.g. Depends(require_role('company_admin', 'tender_manager'))."""

    async def checker(ctx: AuthContext = Depends(get_company_context)) -> AuthContext:
        if ctx.role_name not in allowed_roles:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                f"Role '{ctx.role_name}' is not permitted to perform this action",
            )
        return ctx

    return checker
