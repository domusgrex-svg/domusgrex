"""Contact endpoint acceptance tests: valid, invalid, consent, honeypot, throttle."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from tests.conftest import CONTACT_PAYLOAD


def _started(seconds_ago: float = 10.0) -> str:
    return (datetime.now(timezone.utc) - timedelta(seconds=seconds_ago)).isoformat()


def test_valid_submission_is_stored_with_policy_metadata(client, harness):
    response = client.post("/api/contact", json={**CONTACT_PAYLOAD, "started_at": _started()})
    assert response.status_code == 200
    assert response.json() == {"ok": True}

    rows = harness.submissions()
    assert len(rows) == 1
    row = rows[0]
    assert row.email == "ada@example.com"
    assert row.name == "Ada Lovelace"
    assert row.organization == "Analytical Engines"
    assert row.consent is True
    assert row.consent_at is not None
    assert row.policy_version == "2026-01-draft"
    assert row.started_at is not None
    assert row.fingerprint and len(row.fingerprint) == 16
    assert row.platform is None


def test_platform_support_requires_valid_platform(client, harness):
    payload = {**CONTACT_PAYLOAD, "category": "platform-support", "platform": "nope", "started_at": _started()}
    assert client.post("/api/contact", json=payload).status_code == 422

    payload["platform"] = "opsdomo"
    assert client.post("/api/contact", json=payload).status_code == 200
    assert harness.submissions()[0].platform == "opsdomo"


def test_platform_is_ignored_for_non_support_categories(client, harness):
    payload = {**CONTACT_PAYLOAD, "category": "press", "platform": "myprofile", "started_at": _started()}
    assert client.post("/api/contact", json=payload).status_code == 200
    assert harness.submissions()[0].platform is None


def test_invalid_category_and_short_message_rejected(client, harness):
    assert client.post("/api/contact", json={**CONTACT_PAYLOAD, "category": "sales"}).status_code == 422
    assert client.post("/api/contact", json={**CONTACT_PAYLOAD, "message": "short"}).status_code == 422
    assert client.post("/api/contact", json={**CONTACT_PAYLOAD, "email": "not-an-email"}).status_code == 422
    assert harness.submissions() == []


def test_consent_is_required(client, harness):
    response = client.post("/api/contact", json={**CONTACT_PAYLOAD, "consent": False, "started_at": _started()})
    assert response.status_code == 422
    assert "consent" in response.json()["detail"].lower()
    assert harness.submissions() == []


def test_honeypot_pretends_success_without_storing(client, harness):
    payload = {**CONTACT_PAYLOAD, "website": "http://spam.example", "consent": False}
    response = client.post("/api/contact", json=payload)
    assert response.status_code == 200
    assert response.json() == {"ok": True}
    assert harness.submissions() == []


def test_too_fast_submission_rejected(client, harness):
    response = client.post("/api/contact", json={**CONTACT_PAYLOAD, "started_at": _started(0.2)})
    assert response.status_code == 429
    assert harness.submissions() == []


def test_legacy_elapsed_ms_signal_is_honoured(client, harness):
    assert client.post("/api/contact", json={**CONTACT_PAYLOAD, "elapsed_ms": 500}).status_code == 429
    assert client.post("/api/contact", json={**CONTACT_PAYLOAD, "elapsed_ms": 9000}).status_code == 200


def test_per_client_throttle_counts_and_rejects(client, harness):
    payload = {**CONTACT_PAYLOAD, "started_at": _started()}
    # settings.contact_rate_limit == 3 for this fixture.
    codes = [client.post("/api/contact", json=payload).status_code for _ in range(4)]
    assert codes == [200, 200, 200, 429]
    assert len(harness.submissions()) == 3


def test_spoofed_forwarding_headers_do_not_reset_throttle(client, harness):
    payload = {**CONTACT_PAYLOAD, "started_at": _started()}
    for index in range(3):
        client.post("/api/contact", json=payload, headers={"x-forwarded-for": f"203.0.113.{index}"})
    spoofed = client.post(
        "/api/contact", json=payload, headers={"x-forwarded-for": "198.51.100.7", "cf-connecting-ip": "198.51.100.8"}
    )
    assert spoofed.status_code == 429


def test_trusted_proxy_forwarded_address_is_used(settings, database, resolver):
    """Behind a declared trusted proxy, the forwarded client address is the bucket."""
    from fastapi.testclient import TestClient

    from backend.app import create_app
    from backend.security import client_ip

    proxy_settings = type(settings)(
        **{**settings.__dict__, "trusted_proxy_ips": ("testclient",), "contact_rate_limit": 1}
    )
    app = create_app(settings=proxy_settings, session_resolver=resolver, create_schema=False)
    app.state.database = database
    with TestClient(app) as client:
        payload = {**CONTACT_PAYLOAD, "started_at": _started()}
        assert client.post("/api/contact", json=payload, headers={"x-forwarded-for": "203.0.113.5"}).status_code == 200
        # A different forwarded address is a different bucket.
        assert client.post("/api/contact", json=payload, headers={"x-forwarded-for": "203.0.113.6"}).status_code == 200
        # The same forwarded address again is throttled.
        assert client.post("/api/contact", json=payload, headers={"x-forwarded-for": "203.0.113.6"}).status_code == 429


def _request(peer: str, headers: dict):
    class _Req:
        pass

    req = _Req()
    req.client = type("C", (), {"host": peer})()
    req.headers = headers
    return req


def test_client_ip_ignores_untrusted_forwarding_headers(settings):
    from backend.security import client_ip

    # Untrusted direct peer: the header is ignored entirely.
    assert client_ip(_request("203.0.113.9", {"x-forwarded-for": "1.2.3.4"}), settings) == "203.0.113.9"
    # Trusted loopback edge: the closest proxy's appended entry wins, not the leftmost.
    assert (
        client_ip(_request("127.0.0.1", {"x-forwarded-for": "1.2.3.4, 198.51.100.20"}), settings)
        == "198.51.100.20"
    )
    # Edge-set headers take precedence when present.
    assert client_ip(_request("127.0.0.1", {"cf-connecting-ip": "198.51.100.30"}), settings) == "198.51.100.30"


def test_cross_site_form_post_is_rejected(client, harness):
    response = client.post(
        "/api/contact",
        json={**CONTACT_PAYLOAD, "started_at": _started()},
        headers={"origin": "https://evil.example"},
    )
    assert response.status_code == 403
    assert harness.submissions() == []


def test_trusted_origin_is_accepted(client, harness):
    response = client.post(
        "/api/contact",
        json={**CONTACT_PAYLOAD, "started_at": _started()},
        headers={"origin": "https://domusgrex.example"},
    )
    assert response.status_code == 200
