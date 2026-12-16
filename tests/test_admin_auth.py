"""Admin authorization, sessions, pagination and database-outage behaviour."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from backend.db import Database
from backend.models import ContactSubmission
from tests.conftest import CONTACT_PAYLOAD


def _seed(harness, count: int, category: str = "general") -> None:
    base = datetime(2026, 1, 1, tzinfo=timezone.utc)
    with harness.database.session() as session:
        for index in range(count):
            session.add(
                ContactSubmission(
                    category=category,
                    name=f"Person {index}",
                    email=f"person{index}@example.com",
                    message="Seeded inquiry body that is long enough.",
                    consent=True,
                    consent_at=base,
                    policy_version="2026-01-draft",
                    created_at=base + timedelta(minutes=index),
                )
            )


def test_admin_endpoints_require_a_session(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/admin/submissions").status_code == 401


def test_signed_in_user_without_allowlist_is_forbidden(client, harness):
    harness.login("nobody@example.com")
    response = client.get("/api/auth/me")
    assert response.status_code == 403
    assert "not authorized" in response.json()["detail"].lower()


def test_inactive_allowlist_entry_is_forbidden(client, harness):
    harness.allow_admin("owner@example.com", active=False)
    harness.login("owner@example.com")
    assert client.get("/api/auth/me").status_code == 403


def test_allowlisted_admin_gets_session_user_shape(client, harness):
    harness.allow_admin("Owner@Example.com")
    harness.login("owner@example.com", name="Owner Person", user_id="user-42")
    response = client.get("/api/auth/me")
    assert response.status_code == 200
    assert response.json() == {
        "user": {"id": "user-42", "email": "owner@example.com", "name": "Owner Person"}
    }


def test_unknown_cookie_is_not_authenticated(client, harness):
    client.cookies.set("neon-auth.session_token", "not-a-known-session.sig")
    assert client.get("/api/auth/me").status_code == 401


def test_admin_listing_paginates_with_bounded_page_size(client, harness):
    harness.allow_admin("owner@example.com")
    harness.login("owner@example.com")
    _seed(harness, 5)

    first = client.get("/api/admin/submissions").json()
    assert first["total"] == 5
    assert first["page"] == 1
    assert first["page_size"] == 2  # fixture setting
    assert len(first["submissions"]) == 2
    assert first["pages"] == 3
    assert first["has_more"] is True
    # Newest first.
    assert first["submissions"][0]["email"] == "person4@example.com"

    last = client.get("/api/admin/submissions", params={"page": 3, "page_size": 2}).json()
    assert len(last["submissions"]) == 1
    assert last["has_more"] is False


def test_admin_listing_rejects_oversized_page_and_bad_filter(client, harness):
    harness.allow_admin("owner@example.com")
    harness.login("owner@example.com")
    assert client.get("/api/admin/submissions", params={"page_size": 5000}).status_code == 422
    assert client.get("/api/admin/submissions", params={"category": "bogus"}).status_code == 422


def test_admin_listing_category_filter(client, harness):
    harness.allow_admin("owner@example.com")
    harness.login("owner@example.com")
    _seed(harness, 2, category="press")
    _seed(harness, 1, category="general")
    data = client.get("/api/admin/submissions", params={"category": "press"}).json()
    assert data["total"] == 2
    assert {row["category"] for row in data["submissions"]} == {"press"}


def test_submission_payload_preserves_contract_fields(client, harness):
    harness.allow_admin("owner@example.com")
    harness.login("owner@example.com")
    started = datetime.now(timezone.utc) - timedelta(seconds=12)
    assert client.post("/api/contact", json={**CONTACT_PAYLOAD, "started_at": started.isoformat()}).status_code == 200
    row = client.get("/api/admin/submissions").json()["submissions"][0]
    for key in (
        "id",
        "category",
        "platform",
        "name",
        "email",
        "organization",
        "message",
        "consent",
        "consent_at",
        "policy_version",
        "fingerprint",
        "started_at",
        "created_at",
    ):
        assert key in row
    assert row["email"] == "ada@example.com"
    assert row["consent"] is True
    assert row["started_at"] is not None


def test_admin_call_without_origin_is_rejected(client, harness):
    harness.allow_admin("owner@example.com")
    harness.login("owner@example.com")
    response = client.post("/api/auth/logout")
    assert response.status_code == 403
    assert "origin" in response.json()["detail"].lower()


def test_admin_call_from_untrusted_origin_is_rejected(client, harness):
    harness.allow_admin("owner@example.com")
    harness.login("owner@example.com")
    response = client.post("/api/auth/logout", headers={"origin": "https://attacker.example"})
    assert response.status_code == 403


def test_admin_call_from_trusted_origin_succeeds(client, harness):
    harness.allow_admin("owner@example.com")
    harness.login("owner@example.com")
    response = client.post("/api/auth/logout", headers={"origin": "https://domusgrex.example"})
    assert response.status_code == 200
    assert response.json() == {"ok": True}


def test_auth_service_outage_is_reported_as_503(client, harness):
    harness.allow_admin("owner@example.com")
    harness.login("owner@example.com")
    harness.resolver.unavailable = True
    response = client.get("/api/auth/me")
    assert response.status_code == 503
    assert "temporarily unavailable" in response.json()["detail"].lower()


def test_database_outage_on_admin_listing_returns_generic_503(harness):
    """Allowlist reads fine, the submissions query fails: generic 503, no detail."""
    from backend.db import Base
    from backend.models import AdminAccess

    harness.allow_admin("owner@example.com")
    harness.login("owner@example.com")

    partial = Database("sqlite+pysqlite:///:memory:")
    # Real engine, real schema — but only the allowlist table exists, so the
    # listing query raises a genuine SQLAlchemy error. The owner's grant has to
    # be present here too, otherwise authorization fails with 403 before the
    # listing query is ever attempted.
    Base.metadata.create_all(partial.engine, tables=[AdminAccess.__table__])
    with partial.session() as session:
        session.add(AdminAccess(email="owner@example.com", active=True))
    harness.app.state.database = partial

    response = harness.client.get("/api/admin/submissions")
    assert response.status_code == 503
    assert response.json()["detail"] == "Service temporarily unavailable. Please try again."
    assert "dg_contact" not in response.text
    partial.dispose()


def test_admin_auth_lookup_outage_returns_generic_503(harness):
    harness.allow_admin("owner@example.com")
    harness.login("owner@example.com")
    broken = Database("postgresql+psycopg2://x:x@127.0.0.1:1/none")
    harness.app.state.database = broken
    response = harness.client.get("/api/admin/submissions")
    assert response.status_code == 503
    assert response.json()["detail"] == "Service temporarily unavailable. Please try again."
    broken.dispose()


def test_contact_write_failure_returns_generic_503(harness):
    broken = Database("postgresql+psycopg2://x:x@127.0.0.1:1/none")
    harness.app.state.database = broken
    payload = {**CONTACT_PAYLOAD, "started_at": (datetime.now(timezone.utc) - timedelta(seconds=30)).isoformat()}
    response = harness.client.post("/api/contact", json=payload)
    assert response.status_code == 503
    assert response.json()["detail"] == "Service temporarily unavailable. Please try again."
    assert "x:x" not in response.text
    broken.dispose()


def test_health_ready_reports_unavailable_database(harness):
    broken = Database("postgresql+psycopg2://x:x@127.0.0.1:1/none")
    harness.app.state.database = broken
    response = harness.client.get("/api/health/ready")
    assert response.status_code == 503
    assert response.json()["status"] == "unavailable"
    broken.dispose()
