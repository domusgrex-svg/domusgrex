"""Administrator session validation and authorization.

The session itself is resolved by a pluggable resolver (``app.state.session_resolver``);
production uses :class:`backend.local_auth.LocalSessionResolver` (built-in sign-in).
Every path ends at the same policy step: the resolved email must appear, active,
in the ``dg_admin_access`` allowlist.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol

from fastapi import Depends, HTTPException, Request
from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.models import AdminAccess, as_utc

logger = logging.getLogger(__name__)

SESSION_COOKIE = "dg_session"


class AuthUnavailable(Exception):
    """Raised when sessions cannot be verified right now."""


@dataclass(frozen=True)
class SessionUser:
    id: str
    email: str
    name: str


class SessionResolver(Protocol):
    async def resolve(self, request: Request) -> SessionUser | None: ...


def is_admin_email(session: Session, email: str | None) -> bool:
    if not email:
        return False
    row = session.execute(
        select(AdminAccess).where(
            AdminAccess.email == email.strip().lower(),
            AdminAccess.active.is_(True),
        )
    ).scalar_one_or_none()
    return row is not None


def get_resolver(request: Request) -> SessionResolver:
    return request.app.state.session_resolver


async def get_session_user(
    request: Request,
    resolver: SessionResolver = Depends(get_resolver),
) -> SessionUser:
    """401 unless a valid admin session is presented."""
    try:
        user = await resolver.resolve(request)
    except AuthUnavailable:
        raise HTTPException(status_code=503, detail="Sign-in verification is temporarily unavailable.") from None
    if user is None:
        raise HTTPException(status_code=401, detail="Not authenticated")
    return user


async def require_admin(
    request: Request,
    user: SessionUser = Depends(get_session_user),
) -> SessionUser:
    """Authenticated *and* explicitly allowlisted; a signed-in user is not an admin."""
    database = request.app.state.database
    if database is None:
        raise HTTPException(status_code=503, detail="Service temporarily unavailable. Please try again.")
    session = database.session_factory()
    try:
        allowed = is_admin_email(session, user.email)
    except SQLAlchemyError:
        logger.warning("admin authorization lookup failed")
        raise HTTPException(status_code=503, detail="Service temporarily unavailable. Please try again.") from None
    finally:
        session.close()
    if not allowed:
        raise HTTPException(status_code=403, detail="This account is not authorized for administrative access.")
    return user


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


__all__ = [
    "AuthUnavailable",
    "SESSION_COOKIE",
    "SessionResolver",
    "SessionUser",
    "as_utc",
    "get_session_user",
    "is_admin_email",
    "require_admin",
    "utcnow",
]
