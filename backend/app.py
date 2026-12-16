"""DomusGrex API application factory.

Design notes
------------
* No database work happens at import time. The schema is created and the engine
  disposed inside the app lifespan, and every dependency resolves the engine
  from ``app.state`` so tests can swap in an isolated in-memory SQLite database.
* Authentication is managed Neon Auth only: same-origin proxy under
  ``/api/neon-auth/*`` plus server-side session validation. Authorization is an
  explicit email allowlist in ``dg_admin_access``.
* All tables are ``dg_``-namespaced; nothing is ever dropped or truncated.
"""

from __future__ import annotations

import logging
import mimetypes
from contextlib import asynccontextmanager
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi import APIRouter, Depends, FastAPI, HTTPException, Query, Request
from fastapi.responses import FileResponse, JSONResponse, Response
from pydantic import ValidationError
from sqlalchemy import func, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session
from starlette.middleware.cors import CORSMiddleware

from backend.auth import ManagedSessionResolver, SessionUser, get_session_user, require_admin
from backend.auth_proxy import build_auth_proxy_router
from backend.db import Database
from backend.models import ContactSubmission
from backend.schemas import VALID_CATEGORIES, VALID_PLATFORMS, ContactInput
from backend.security import (
    client_bucket,
    fingerprint,
    hit_rate_limit,
    origin_check_failure,
    purge_old_rate_limits,
)
from backend.settings import Settings, load_settings

logger = logging.getLogger("domusgrex.api")

# Client-side routes that must serve the SPA shell (see frontend router).
SPA_ROUTES = (
    "/",
    "/platforms",
    "/about",
    "/contact",
    "/privacy",
    "/terms",
    "/accessibility",
    "/admin",
    "/admin/login",
)
SPA_ROUTE_PREFIXES = ("/platforms/",)


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _get_database(request: Request) -> Database:
    database: Database | None = getattr(request.app.state, "database", None)
    if database is None:
        raise _service_unavailable()
    return database


def _service_unavailable() -> JSONResponse:
    return JSONResponse({"detail": "Service temporarily unavailable. Please try again."}, status_code=503)


def get_db(request: Request):
    """Yield a session; SQL failures surface as a generic 503."""
    database = _get_database(request)
    session = database.session_factory()
    try:
        yield session
    finally:
        session.close()


# ---------------------------------------------------------------- routes


def build_api_router(settings: Settings) -> APIRouter:
    router = APIRouter(prefix="/api")

    @router.get("/")
    async def root() -> dict:
        return {"message": "domusgrex.ltd API"}

    # -- contact ---------------------------------------------------------

    @router.post("/contact")
    async def submit_contact(payload: ContactInput, request: Request, db: Session = Depends(get_db)):
        # Honeypot: real users never fill this. Pretend success, store nothing.
        if payload.website:
            return {"ok": True}

        if not payload.consent:
            return JSONResponse({"detail": "Privacy consent is required."}, status_code=422)
        if payload.category not in VALID_CATEGORIES:
            return JSONResponse({"detail": "Please choose a valid inquiry category."}, status_code=422)
        if payload.category == "platform-support":
            if not payload.platform or payload.platform not in VALID_PLATFORMS:
                return JSONResponse(
                    {"detail": "Please choose the platform your message is about."}, status_code=422
                )

        now = _now()
        started_at = payload.started_at
        if started_at is None and payload.elapsed_ms is not None:
            started_at = now - timedelta(milliseconds=payload.elapsed_ms)
        if started_at is not None:
            elapsed_ms = (now - started_at).total_seconds() * 1000
            if 0 <= elapsed_ms < settings.contact_min_submit_ms:
                return JSONResponse(
                    {"detail": "The form was submitted too quickly. Please try again."}, status_code=429
                )

        bucket = client_bucket(request, settings, "contact")
        try:
            allowed = hit_rate_limit(
                db,
                bucket,
                settings.contact_rate_limit,
                settings.contact_rate_window_seconds,
                now=now,
            )
            if not allowed:
                db.rollback()
                return JSONResponse(
                    {"detail": "Too many messages from this address. Please try again later."},
                    status_code=429,
                )

            submission = ContactSubmission(
                category=payload.category,
                platform=payload.platform if payload.category == "platform-support" else None,
                name=payload.name.strip(),
                email=str(payload.email).lower(),
                organization=(payload.organization or "").strip() or None,
                message=payload.message.strip(),
                consent=payload.consent,
                consent_at=now,
                policy_version=settings.privacy_policy_version,
                fingerprint=fingerprint(request, settings),
                started_at=started_at,
                created_at=now,
                source_system="web",
            )
            db.add(submission)
            purge_old_rate_limits(db)
            db.commit()
        except SQLAlchemyError:
            db.rollback()
            logger.warning("contact submission failed to persist")
            return _service_unavailable()

        logger.info("Contact submission stored: category=%s", payload.category)
        return {"ok": True}

    # -- managed auth ----------------------------------------------------

    @router.get("/auth/me")
    async def auth_me(user: SessionUser = Depends(require_admin)):
        return {"user": {"id": user.id, "email": user.email, "name": user.name}}

    @router.post("/auth/logout")
    async def auth_logout(user: SessionUser = Depends(get_session_user)):
        # The managed SDK clears its own cookies; this is a compatibility endpoint.
        return {"ok": True}

    # -- admin -----------------------------------------------------------

    @router.get("/admin/submissions")
    async def list_submissions(
        request: Request,
        page: int = Query(1, ge=1, le=10_000),
        page_size: int = Query(settings.admin_page_size, ge=1, le=settings.admin_max_page_size),
        category: str | None = Query(None, max_length=32),
        user: SessionUser = Depends(require_admin),
        db: Session = Depends(get_db),
    ):
        filters = []
        if category:
            if category not in VALID_CATEGORIES:
                return JSONResponse({"detail": "Unknown category filter."}, status_code=422)
            filters.append(ContactSubmission.category == category)
        try:
            total = db.execute(
                select(func.count()).select_from(ContactSubmission).where(*filters)
            ).scalar_one()
            rows = (
                db.execute(
                    select(ContactSubmission)
                    .where(*filters)
                    .order_by(ContactSubmission.created_at.desc(), ContactSubmission.id.desc())
                    .limit(page_size)
                    .offset((page - 1) * page_size)
                )
                .scalars()
                .all()
            )
        except SQLAlchemyError:
            logger.warning("submission listing failed")
            return _service_unavailable()

        pages = (total + page_size - 1) // page_size if total else 0
        return {
            "submissions": [row.to_public() for row in rows],
            "page": page,
            "page_size": page_size,
            "total": total,
            "pages": pages,
            "has_more": page * page_size < total,
        }

    return router


def build_health_router() -> APIRouter:
    router = APIRouter()

    @router.get("/api/health")
    @router.get("/api/health/live")
    async def live() -> dict:
        return {"status": "ok"}

    @router.get("/api/health/ready")
    async def ready(request: Request) -> Response:
        database: Database | None = getattr(request.app.state, "database", None)
        if database is None:
            return JSONResponse({"status": "unavailable", "database": "not configured"}, status_code=503)
        try:
            with database.engine.connect() as connection:
                connection.exec_driver_sql("SELECT 1")
        except SQLAlchemyError:
            return JSONResponse({"status": "unavailable", "database": "unreachable"}, status_code=503)
        return JSONResponse({"status": "ready", "database": "ok"}, status_code=200)

    return router


# ---------------------------------------------------------------- static

_CONTENT_TYPES = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".avif": "image/avif",
    ".ico": "image/x-icon",
    ".txt": "text/plain; charset=utf-8",
    ".xml": "application/xml",
    ".woff": "font/woff",
    ".woff2": "font/woff2",
}


def _content_type(path: Path) -> str:
    return _CONTENT_TYPES.get(path.suffix.lower()) or mimetypes.guess_type(path.name)[0] or "application/octet-stream"


def _is_spa_route(path: str) -> bool:
    if path in SPA_ROUTES:
        return True
    return any(path.startswith(prefix) for prefix in SPA_ROUTE_PREFIXES)


def mount_static(app: FastAPI, dist: Path) -> None:
    """Serve the built SPA with a known-route fallback, after API routes.

    Unknown ``/api`` paths and missing asset files stay real 404s instead of
    being masked by an SPA shell response.
    """
    dist = Path(dist)
    index_file = dist / "index.html"

    @app.get("/{full_path:path}", include_in_schema=False)
    async def spa_fallback(full_path: str):
        if full_path.startswith("api/") or full_path == "api":
            return JSONResponse({"detail": "Not found"}, status_code=404)

        root = index_file.parent.resolve()
        if full_path:
            candidate = (root / full_path).resolve()
            if candidate == root or not candidate.is_relative_to(root):
                return JSONResponse({"detail": "Not found"}, status_code=404)
            if candidate.is_file():
                return FileResponse(
                    candidate,
                    media_type=_content_type(candidate),
                    headers={"Cache-Control": "public, max-age=3600"},
                )

        if not index_file.is_file():
            return JSONResponse({"detail": "Frontend build not found."}, status_code=404)

        route = f"/{full_path}".rstrip("/") or "/"
        if _is_spa_route(route):
            return FileResponse(
                index_file,
                media_type="text/html; charset=utf-8",
                headers={"Cache-Control": "no-cache, no-store, must-revalidate"},
            )
        if "." not in Path(full_path).name:
            return FileResponse(index_file, status_code=404, media_type="text/html; charset=utf-8",
                                headers={"Cache-Control": "no-store"})
        return JSONResponse({"detail": "Not found"}, status_code=404)


# ---------------------------------------------------------------- app


def create_app(
    settings: Settings | None = None,
    *,
    database_url: str | None = None,
    frontend_dist: Path | str | None = None,
    session_resolver=None,
    create_schema: bool = True,
) -> FastAPI:
    """Build the application. Tests pass their own database/resolver overrides."""
    settings = settings or load_settings()
    overrides: dict = {}
    if database_url:
        overrides["database_url"] = database_url
    if frontend_dist is not None:
        overrides["frontend_dist"] = Path(frontend_dist)
    if overrides:
        settings = replace(settings, **overrides)
    dist = Path(settings.frontend_dist)

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        database: Database | None = None
        if app.state.database is None and settings.database_url:
            database = Database(settings.database_url)
            app.state.database = database
            app.state.owns_database = True
        if create_schema and app.state.database is not None:
            try:
                app.state.database.create_all()
            except SQLAlchemyError:
                logger.error("schema initialization failed")
        try:
            yield
        finally:
            if getattr(app.state, "owns_database", False) and app.state.database is not None:
                app.state.database.dispose()
                app.state.database = None
                app.state.owns_database = False

    app = FastAPI(title="domusgrex.ltd API", docs_url=None, redoc_url=None, openapi_url=None, lifespan=lifespan)
    app.state.settings = settings
    app.state.database = None
    app.state.owns_database = False
    app.state.session_resolver = session_resolver or ManagedSessionResolver(settings)

    @app.middleware("http")
    async def harden(request: Request, call_next):
        failure = origin_check_failure(request, settings)
        if failure:
            return JSONResponse({"detail": failure}, status_code=403)
        response = await call_next(request)
        headers = response.headers
        headers.setdefault("X-Content-Type-Options", "nosniff")
        headers.setdefault("X-Frame-Options", "DENY")
        headers.setdefault("Referrer-Policy", "strict-origin-when-cross-origin")
        headers.setdefault("Permissions-Policy", "geolocation=(), microphone=(), camera=()")
        headers.setdefault("Cross-Origin-Opener-Policy", "same-origin")
        if request.url.path.startswith("/api"):
            headers.setdefault("Cache-Control", "no-store")
        if request.url.scheme == "https":
            headers.setdefault("Strict-Transport-Security", "max-age=31536000; includeSubDomains")
        return response

    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(_request: Request, _exc: SQLAlchemyError):
        logger.warning("database error surfaced as 503")
        return _service_unavailable()

    @app.exception_handler(ValidationError)
    async def validation_error_handler(_request: Request, exc: ValidationError):
        return JSONResponse({"detail": "Invalid request."}, status_code=422)

    app.include_router(build_health_router())
    app.include_router(build_api_router(settings))
    app.include_router(build_auth_proxy_router(settings.neon_auth_url))
    mount_static(app, dist)

    origins = list(settings.trusted_origins)
    if origins:
        app.add_middleware(
            CORSMiddleware,
            allow_credentials=True,
            allow_origins=origins,
            allow_methods=["GET", "POST", "OPTIONS"],
            allow_headers=["content-type", "authorization", "x-requested-with"],
        )

    return app


def __getattr__(name: str):
    """Module-level ``app`` is built lazily so importing the module does no DB work."""
    if name == "app":
        instance = create_app()
        globals()["app"] = instance
        return instance
    raise AttributeError(name)
