"""Built-in administrator sign-in (replaces the hosted Neon Auth service).

* Passwords: scrypt (N=2**14, r=8, p=1, 64-byte key), stored as
  ``scrypt$<n>$<r>$<p>$<salt hex>$<key hex>`` in ``dg_admin_credentials``.
  Passwords are set only by the operator command
  ``python -m backend.provision set-password --email ...`` (read from stdin).
* Sessions: a random token in an HttpOnly cookie; only its SHA-256 is stored
  (``dg_admin_sessions``), so a database leak does not leak live sessions.
* Authorization is unchanged: the email must also be active in ``dg_admin_access``.

Endpoints (JSON):
  POST /api/auth/login   {email, password}   sets the session cookie
  POST /api/auth/logout                      ends the session, clears the cookie
  GET  /api/auth/me                          (in app.py) the signed-in admin
"""

from __future__ import annotations

import hashlib
import hmac
import logging
import secrets
import unicodedata
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field
from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError

from backend.auth import SESSION_COOKIE, SessionUser
from backend.models import AdminAccess, AdminCredential, AdminSession, as_utc
from backend.security import client_bucket, hit_rate_limit
from backend.settings import Settings

logger = logging.getLogger("domusgrex.auth")

SESSION_DAYS = 14
LOGIN_LIMIT = 8  # attempts per client per window
LOGIN_WINDOW_SECONDS = 900
MIN_PASSWORD_LENGTH = 12
_N, _R, _P, _DKLEN = 2**14, 8, 1, 64
# Verifying against this keeps the response time the same for unknown emails.
_DUMMY_HASH = None


# ---------------------------------------------------------------- passwords


def _derive(password: str, salt: bytes, n: int, r: int, p: int, dklen: int) -> bytes:
    data = unicodedata.normalize("NFKC", password).encode("utf-8")
    return hashlib.scrypt(data, salt=salt, n=n, r=r, p=p, dklen=dklen, maxmem=128 * 1024 * 1024)


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    key = _derive(password, salt, _N, _R, _P, _DKLEN)
    return f"scrypt${_N}${_R}${_P}${salt.hex()}${key.hex()}"


def verify_password(stored: str | None, password: str) -> bool:
    global _DUMMY_HASH
    if not stored:
        _DUMMY_HASH = _DUMMY_HASH or hash_password(secrets.token_hex(8))
        stored, valid = _DUMMY_HASH, False
    else:
        valid = True
    try:
        algo, n, r, p, salt_hex, key_hex = stored.split("$")
        if algo != "scrypt":
            return False
        expected = bytes.fromhex(key_hex)
        actual = _derive(password, bytes.fromhex(salt_hex), int(n), int(r), int(p), len(expected))
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(actual, expected) and valid


def password_problem(password: str) -> str | None:
    if len(password) < MIN_PASSWORD_LENGTH:
        return f"Use at least {MIN_PASSWORD_LENGTH} characters."
    if len(password) > 256:
        return "Use at most 256 characters."
    return None


# ---------------------------------------------------------------- sessions


def token_digest(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _now() -> datetime:
    return datetime.now(timezone.utc)


class LocalSessionResolver:
    """Resolves the ``dg_session`` cookie to the signed-in administrator."""

    async def resolve(self, request: Request) -> SessionUser | None:
        token = request.cookies.get(SESSION_COOKIE, "")
        if not token or len(token) > 200:
            return None
        database = getattr(request.app.state, "database", None)
        if database is None:
            return None
        session = database.session_factory()
        try:
            row = session.execute(
                select(AdminSession, AdminCredential)
                .join(AdminCredential, AdminCredential.email == AdminSession.email)
                .where(AdminSession.token_hash == token_digest(token))
            ).first()
        except SQLAlchemyError:
            return None
        finally:
            session.close()
        if not row:
            return None
        sess, cred = row
        if as_utc(sess.expires_at) <= _now():
            return None
        return SessionUser(id=cred.email, email=cred.email, name=cred.name or cred.email)


# ---------------------------------------------------------------- routes


class LoginInput(BaseModel):
    email: str = Field(min_length=3, max_length=320)
    password: str = Field(min_length=1, max_length=256)


def _cookie_secure(request: Request) -> bool:
    proto = request.headers.get("x-forwarded-proto", request.url.scheme)
    return proto.split(",")[0].strip() == "https"


def build_local_auth_router(settings: Settings) -> APIRouter:
    router = APIRouter(prefix="/api/auth")

    @router.post("/login")
    async def login(payload: LoginInput, request: Request):
        database = getattr(request.app.state, "database", None)
        if database is None:
            return JSONResponse({"detail": "Service temporarily unavailable. Please try again."}, status_code=503)
        email = payload.email.strip().lower()
        session = database.session_factory()
        try:
            if not hit_rate_limit(session, client_bucket(request, settings, "login"),
                                  LOGIN_LIMIT, LOGIN_WINDOW_SECONDS):
                session.commit()
                return JSONResponse({"detail": "Too many sign-in attempts. Please wait 15 minutes."},
                                    status_code=429)
            session.commit()
            cred = session.get(AdminCredential, email)
            allowed = session.execute(
                select(AdminAccess).where(AdminAccess.email == email, AdminAccess.active.is_(True))
            ).scalar_one_or_none()
            ok = verify_password(cred.password_hash if cred else None, payload.password)
            if not (ok and allowed):
                logger.info("admin sign-in refused")
                return JSONResponse({"detail": "Email or password is incorrect."}, status_code=401)
            token = secrets.token_urlsafe(32)
            now = _now()
            session.execute(delete(AdminSession).where(AdminSession.expires_at < now))
            session.add(AdminSession(token_hash=token_digest(token), email=email, created_at=now,
                                     expires_at=now + timedelta(days=SESSION_DAYS)))
            session.commit()
        except SQLAlchemyError:
            session.rollback()
            logger.warning("admin sign-in failed (database)")
            return JSONResponse({"detail": "Service temporarily unavailable. Please try again."}, status_code=503)
        finally:
            session.close()
        resp = JSONResponse({"user": {"id": email, "email": email, "name": cred.name or email}})
        resp.set_cookie(SESSION_COOKIE, token, max_age=SESSION_DAYS * 86400, path="/", httponly=True,
                        secure=_cookie_secure(request), samesite="lax")
        return resp

    @router.post("/logout")
    async def logout(request: Request):
        token = request.cookies.get(SESSION_COOKIE, "")
        database = getattr(request.app.state, "database", None)
        if token and database is not None:
            session = database.session_factory()
            try:
                session.execute(delete(AdminSession).where(AdminSession.token_hash == token_digest(token)))
                session.commit()
            except SQLAlchemyError:
                session.rollback()
            finally:
                session.close()
        resp = JSONResponse({"ok": True})
        resp.delete_cookie(SESSION_COOKIE, path="/")
        return resp

    return router
