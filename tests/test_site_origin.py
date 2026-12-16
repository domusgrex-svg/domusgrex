"""Acceptance tests for the public site origin (SITE_URL, default https://domusgrex.ltd).

Forms posted from the live site (and its www host) are accepted; lookalike hosts,
the retired Workshop preview host and cross-site initiators are rejected.

Everything runs through the real application and a real (isolated, in-memory
SQLite) database; nothing reaches the live database.
"""

from __future__ import annotations

from collections.abc import Iterator
from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient

from backend.app import create_app
from backend.db import Database
from backend.models import ContactSubmission
from backend.settings import Settings, load_settings
from tests.conftest import CONTACT_PAYLOAD

PREVIEW_ORIGIN = "https://domusgrex.ltd"
OTHER_PROJECT_PREVIEW = "https://4bfad9d5.preview.workshop.ai"


def _started(seconds_ago: float = 10.0) -> str:
    return (datetime.now(timezone.utc) - timedelta(seconds=seconds_ago)).isoformat()


def _payload() -> dict:
    return {**CONTACT_PAYLOAD, "started_at": _started()}


@pytest.fixture
def preview_settings(monkeypatch, tmp_path) -> Settings:
    """Settings produced by ``load_settings`` (no env overrides for origins)."""
    # Hermetic: no extra trusted origins and no custom domain steering trust.
    monkeypatch.delenv("TRUSTED_ORIGINS", raising=False)
    monkeypatch.delenv("SITE_URL", raising=False)
    dist = tmp_path / "dist"
    dist.mkdir()
    (dist / "index.html").write_text("<!doctype html><div id=root></div>", encoding="utf-8")
    return load_settings(
        database_url="sqlite+pysqlite:///:memory:",
        frontend_dist=dist,
        privacy_policy_version="2026-01-draft",
    )


@pytest.fixture
def preview_database() -> Iterator[Database]:
    db = Database("sqlite+pysqlite:///:memory:")
    db.create_all()
    yield db
    db.dispose()


@pytest.fixture
def preview_client(preview_settings: Settings, preview_database: Database) -> Iterator[TestClient]:
    app = create_app(settings=preview_settings, create_schema=False)
    app.state.database = preview_database
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client


def _submissions(database: Database) -> list[ContactSubmission]:
    with database.session() as session:
        return session.query(ContactSubmission).order_by(ContactSubmission.created_at).all()


def test_load_settings_trusts_site_origin_by_default(preview_settings: Settings):
    assert PREVIEW_ORIGIN in preview_settings.trusted_origins

    from backend.security import is_trusted_origin

    assert is_trusted_origin(PREVIEW_ORIGIN, preview_settings) is True


def test_contact_from_preview_origin_is_accepted_and_persisted(
    preview_client: TestClient, preview_database: Database
):
    response = preview_client.post(
        "/api/contact",
        json=_payload(),
        headers={"origin": PREVIEW_ORIGIN, "sec-fetch-site": "same-origin"},
    )
    assert response.status_code == 200
    assert response.json() == {"ok": True}

    rows = _submissions(preview_database)
    assert len(rows) == 1
    assert rows[0].email == "ada@example.com"
    assert rows[0].policy_version == "2026-01-draft"


def test_preview_origin_with_referer_only_is_accepted(preview_client: TestClient, preview_database: Database):
    """Browsers may omit Origin on some submissions; Referer carries the origin."""
    response = preview_client.post(
        "/api/contact",
        json=_payload(),
        headers={"referer": f"{PREVIEW_ORIGIN}/contact", "sec-fetch-site": "same-origin"},
    )
    assert response.status_code == 200
    assert len(_submissions(preview_database)) == 1


@pytest.mark.parametrize(
    "origin",
    [
        "https://evil.example",
        # Lookalike that merely embeds the trusted host.
        "https://evil.example/domusgrex.ltd",
        # Suffix / prefix padding around the trusted host.
        "https://domusgrex.ltd.evil.example",
        "https://domusgrex-ltd.example",
        "https://xdomusgrex.ltd",
        "https://ltd",
        # Userinfo trick: the real host is behind an ``@``.
        "https://domusgrex.ltd@evil.example",
        # Lookalike TLD.
        "https://domusgrex.ltd.evil",
    ],
)
def test_hostile_origins_are_rejected(
    preview_client: TestClient, preview_database: Database, origin: str
):
    response = preview_client.post(
        "/api/contact",
        json=_payload(),
        headers={"origin": origin, "sec-fetch-site": "same-origin"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Request origin is not allowed."
    assert _submissions(preview_database) == []


def test_retired_workshop_preview_origin_is_rejected(
    preview_client: TestClient, preview_database: Database
):
    response = preview_client.post(
        "/api/contact",
        json=_payload(),
        headers={"origin": OTHER_PROJECT_PREVIEW, "sec-fetch-site": "same-origin"},
    )
    assert response.status_code == 403
    assert _submissions(preview_database) == []


def test_cross_site_fetch_from_trusted_origin_is_rejected(
    preview_client: TestClient, preview_database: Database
):
    """A cross-site initiator is rejected even when the Origin looks trusted."""
    response = preview_client.post(
        "/api/contact",
        json=_payload(),
        headers={"origin": PREVIEW_ORIGIN, "sec-fetch-site": "cross-site"},
    )
    assert response.status_code == 403
    assert response.json()["detail"] == "Cross-site request rejected."
    assert _submissions(preview_database) == []


def test_www_host_is_trusted(preview_settings: Settings):
    from backend.security import is_trusted_origin

    assert is_trusted_origin("https://www.domusgrex.ltd", preview_settings) is True
