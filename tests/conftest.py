"""Shared fixtures.

Tests run against real implementations: a real SQLAlchemy engine over in-memory
SQLite (isolated per test through ``StaticPool``) and a real resolver object
that implements the managed-session protocol. Nothing reaches the live Neon
database and no application behaviour is stubbed out.
"""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from backend.app import create_app
from backend.auth import SessionUser
from backend.db import Database
from backend.models import AdminAccess, ContactSubmission
from backend.settings import Settings


class SessionOverrides:
    """Real resolver implementation: maps a cookie value to a managed session.

    The production resolver asks the managed auth service. This stands in for
    that provider so tests exercise the real authorization path without network
    access, and can also simulate the service being unavailable.
    """

    def __init__(self) -> None:
        self.sessions: dict[str, SessionUser] = {}
        self.unavailable = False
        self.calls = 0

    def register(self, token: str, user: SessionUser) -> None:
        self.sessions[token] = user

    async def resolve(self, request):
        from backend.auth import AuthUnavailable

        self.calls += 1
        if self.unavailable:
            raise AuthUnavailable("simulated outage")
        cookie = request.cookies.get("neon-auth.session_token")
        if not cookie:
            return None
        return self.sessions.get(cookie.split(".")[0])


@pytest.fixture
def database() -> Iterator[Database]:
    db = Database("sqlite+pysqlite:///:memory:")
    db.create_all()
    yield db
    db.dispose()


@pytest.fixture
def resolver() -> SessionOverrides:
    return SessionOverrides()


@pytest.fixture
def settings(tmp_path) -> Settings:
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<!doctype html><div id=root></div>", encoding="utf-8")
    (dist / "assets").mkdir()
    (dist / "assets" / "app.js").write_text("console.log('x')", encoding="utf-8")
    return Settings(
        database_url="sqlite+pysqlite:///:memory:",
        direct_url=None,
        neon_auth_url=None,
        frontend_dist=dist,
        trusted_origins=("https://domusgrex.example",),
        privacy_policy_version="2026-01-draft",
        contact_rate_limit=3,
        contact_rate_window_seconds=900,
        contact_min_submit_ms=3000,
        admin_page_size=2,
        admin_max_page_size=10,
    )


class AppHarness:
    def __init__(self, app, client: TestClient, database: Database, resolver: SessionOverrides):
        self.app = app
        self.client = client
        self.database = database
        self.resolver = resolver

    def session(self):
        return self.database.session_factory()

    def allow_admin(self, email: str, *, active: bool = True) -> None:
        with self.database.session() as session:
            session.add(AdminAccess(email=email.lower(), active=active))

    def login(self, email: str, *, name: str = "Owner", token: str | None = None, user_id: str = "u-1"):
        # Cookie values are "token.signature"; keep the token part dot-free.
        token = token or f"session-{len(self.resolver.sessions) + 1}"
        self.resolver.register(token, SessionUser(id=user_id, email=email, name=name))
        self.client.cookies.set("neon-auth.session_token", f"{token}.signed")
        return token

    def logout(self) -> None:
        self.client.cookies.clear()

    def submissions(self) -> list[ContactSubmission]:
        with self.database.session() as session:
            return session.query(ContactSubmission).order_by(ContactSubmission.created_at).all()


@pytest.fixture
def harness(settings: Settings, database: Database, resolver: SessionOverrides) -> Iterator[AppHarness]:
    app = create_app(settings=settings, session_resolver=resolver, create_schema=False)
    app.state.database = database
    with TestClient(app, raise_server_exceptions=False) as client:
        yield AppHarness(app, client, database, resolver)


@pytest.fixture
def client(harness: AppHarness) -> TestClient:
    return harness.client


CONTACT_PAYLOAD = {
    "category": "general",
    "platform": None,
    "name": "Ada Lovelace",
    "email": "Ada@Example.com",
    "organization": "Analytical Engines",
    "message": "I would like to discuss a partnership with your platform team.",
    "consent": True,
    "website": "",
}
