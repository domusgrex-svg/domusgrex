"""Managed Neon Auth session validation and administrator authorization.

There are no local passwords, hashes, tokens or sessions in this application.
A browser session is validated either by asking the managed auth service
(``/get-session``) with the browser's own cookie header, or by joining the
managed ``neon_auth.session`` / ``neon_auth."user"`` tables on the token. Both
paths end at the same policy step: the resolved email must appear in the
``dg_admin_access`` allowlist.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Protocol

import httpx
from fastapi import Depends, HTTPException, Request
from sqlalchemy import select, text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.models import AdminAccess, as_utc
from backend.settings import Settings

logger = logging.getLogger(__name__)

SESSION_COOKIE_MARKER = "neon-auth.session_token"
MAX_COOKIE_HEADER = 8192


class AuthUnavailable(Exception):
    """Raised when the managed auth service cannot be reached or answered."""


@dataclass(frozen=True)
class SessionUser:
    id: str
    email: str
    name: str


class SessionResolver(Protocol):
    async def resolve(self, request: Request) -> SessionUser | None: ...


def neon_cookies_present(request: Request) -> bool:
    return any(SESSION_COOKIE_MARKER in name for name in request.cookies.keys())


def _cookie_header(request: Request) -> str:
    return request.headers.get("cookie", "")[:MAX_COOKIE_HEADER]


def _user_from_payload(payload: object) -> SessionUser | None:
    if not isinstance(payload, dict):
        return None
    user = payload.get("user")
    if not isinstance(user, dict) or not payload.get("session"):
        return None
    if user.get("banned"):
        return None
    user_id = user.get("id")
    email = user.get("email")
    if not user_id or not email:
        return None
    name = user.get("name") or str(email)
    return SessionUser(id=str(user_id), email=str(email), name=str(name))


async def fetch_managed_session(settings: Settings, request: Request) -> SessionUser | None:
    """Validate the browser session against the managed auth endpoint."""
    base = (settings.neon_auth_url or "").rstrip("/")
    if not base:
        raise AuthUnavailable("managed auth endpoint is not configured")
    headers = {"cookie": _cookie_header(request), "accept": "application/json"}
    try:
        async with httpx.AsyncClient(timeout=settings.auth_timeout_seconds) as client:
            response = await client.get(f"{base}/get-session", headers=headers)
    except httpx.HTTPError:
        # Never include the upstream URL in logs or responses.
        logger.warning("managed auth session check failed (transport)")
        raise AuthUnavailable("session verification unavailable") from None
    if response.status_code in (401, 403, 404):
        return None
    if response.status_code >= 500:
        raise AuthUnavailable("session verification unavailable")
    if response.status_code != 200:
        return None
    try:
        payload = response.json()
    except ValueError:
        raise AuthUnavailable("session verification returned invalid data") from None
    return _user_from_payload(payload)


def fetch_session_from_database(session: Session, request: Request) -> SessionUser | None:
    """Fallback: join the managed auth tables using the signed session token.

    The comparison uses a bound timestamp rather than ``NOW()`` so the same
    query also runs on SQLite in tests.
    """
    cookie_value = ""
    for name, value in request.cookies.items():
        if SESSION_COOKIE_MARKER in name:
            cookie_value = value
            break
    if not cookie_value:
        return None
    token = cookie_value.split(".")[0][:512]
    try:
        row = session.execute(
            text(
                'SELECT u.id, u.email, u.name FROM neon_auth.session s '
                'JOIN neon_auth."user" u ON s."userId" = u.id '
                'WHERE s.token = :t AND s."expiresAt" > :now'
            ),
            {"t": token, "now": datetime.now(timezone.utc)},
        ).first()
    except SQLAlchemyError:
        return None
    if not row:
        return None
    return SessionUser(id=str(row[0]), email=str(row[1]), name=str(row[2] or row[1]))


class ManagedSessionResolver:
    """Preferred resolver: managed endpoint first, schema join as fallback."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def resolve(self, request: Request) -> SessionUser | None:
        if not neon_cookies_present(request):
            return None
        if self.settings.neon_auth_url:
            return await fetch_managed_session(self.settings, request)
        from backend.db import Database  # local import keeps module import side-effect free

        database: Database | None = getattr(request.app.state, "database", None)
        if database is None:
            return None
        session = database.session_factory()
        try:
            return fetch_session_from_database(session, request)
        except SQLAlchemyError:
            return None
        finally:
            session.close()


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
    """401 unless a valid managed session is presented."""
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
    "ManagedSessionResolver",
    "SessionResolver",
    "SessionUser",
    "as_utc",
    "fetch_session_from_database",
    "get_session_user",
    "is_admin_email",
    "require_admin",
    "utcnow",
]
