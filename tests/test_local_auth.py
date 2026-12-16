"""Built-in admin sign-in end to end: real resolver, real password hashing, real cookies."""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from backend.app import create_app
from backend.db import Database
from backend.local_auth import hash_password, verify_password
from backend.models import AdminAccess, AdminSession
from backend.provision import revoke_admin, set_password

ORIGIN = {"origin": "https://domusgrex.example"}
PASSWORD = "correct horse battery staple"


@pytest.fixture
def auth_client(settings):
    db = Database("sqlite+pysqlite:///:memory:")
    db.create_all()
    app = create_app(settings=settings, create_schema=False)  # default LocalSessionResolver
    app.state.database = db
    with TestClient(app, raise_server_exceptions=False) as client:
        yield client, db
    db.dispose()


def _owner(db, email="owner@example.com"):
    with db.session() as s:
        set_password(s, email, PASSWORD, name="Owner")


def test_password_hash_round_trip():
    stored = hash_password(PASSWORD)
    assert stored.startswith("scrypt$") and PASSWORD not in stored
    assert verify_password(stored, PASSWORD)
    assert not verify_password(stored, PASSWORD + "x")
    assert not verify_password(None, PASSWORD)
    assert not verify_password("garbage", PASSWORD)


def test_short_password_is_refused(auth_client):
    _, db = auth_client
    with db.session() as s, pytest.raises(ValueError):
        set_password(s, "owner@example.com", "short")


def test_sign_in_me_and_sign_out(auth_client):
    client, db = auth_client
    _owner(db)
    r = client.post("/api/auth/login", json={"email": "Owner@Example.com", "password": PASSWORD}, headers=ORIGIN)
    assert r.status_code == 200, r.text
    assert "dg_session" in r.headers["set-cookie"] and "HttpOnly" in r.headers["set-cookie"]
    me = client.get("/api/auth/me")
    assert me.status_code == 200
    assert me.json()["user"]["email"] == "owner@example.com"
    assert client.get("/api/admin/submissions").status_code == 200
    # the cookie value itself is never stored
    with db.session() as s:
        stored = s.execute(select(AdminSession.token_hash)).scalars().all()
    assert len(stored) == 1 and client.cookies.get("dg_session") not in stored

    assert client.post("/api/auth/logout", headers=ORIGIN).status_code == 200
    assert client.get("/api/auth/me").status_code == 401


def test_wrong_password_and_unknown_email_look_the_same(auth_client):
    client, db = auth_client
    _owner(db)
    a = client.post("/api/auth/login", json={"email": "owner@example.com", "password": "wrong password!"}, headers=ORIGIN)
    b = client.post("/api/auth/login", json={"email": "nobody@example.com", "password": "wrong password!"}, headers=ORIGIN)
    assert a.status_code == b.status_code == 401
    assert a.json() == b.json()


def test_revoked_admin_cannot_sign_in_or_use_old_session(auth_client):
    client, db = auth_client
    _owner(db)
    assert client.post("/api/auth/login", json={"email": "owner@example.com", "password": PASSWORD},
                       headers=ORIGIN).status_code == 200
    with db.session() as s:
        revoke_admin(s, "owner@example.com")
    assert client.get("/api/auth/me").status_code == 403
    assert client.post("/api/auth/login", json={"email": "owner@example.com", "password": PASSWORD},
                       headers=ORIGIN).status_code == 401


def test_expired_session_is_rejected(auth_client):
    client, db = auth_client
    _owner(db)
    client.post("/api/auth/login", json={"email": "owner@example.com", "password": PASSWORD}, headers=ORIGIN)
    with db.session() as s:
        for row in s.execute(select(AdminSession)).scalars():
            row.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    assert client.get("/api/auth/me").status_code == 401


def test_password_change_signs_out_other_sessions(auth_client):
    client, db = auth_client
    _owner(db)
    client.post("/api/auth/login", json={"email": "owner@example.com", "password": PASSWORD}, headers=ORIGIN)
    with db.session() as s:
        set_password(s, "owner@example.com", PASSWORD + " v2")
    assert client.get("/api/auth/me").status_code == 401


def test_login_is_throttled(auth_client):
    client, db = auth_client
    codes = [client.post("/api/auth/login", json={"email": "x@example.com", "password": "nope nope nope"},
                         headers=ORIGIN).status_code for _ in range(10)]
    assert codes[:8] == [401] * 8 and codes[-1] == 429


def test_login_needs_a_trusted_origin(auth_client):
    client, db = auth_client
    _owner(db)
    body = {"email": "owner@example.com", "password": PASSWORD}
    assert client.post("/api/auth/login", json=body).status_code == 403
    assert client.post("/api/auth/login", json=body, headers={"origin": "https://evil.example"}).status_code == 403


def test_allowlist_without_password_cannot_sign_in(auth_client):
    client, db = auth_client
    with db.session() as s:
        s.add(AdminAccess(email="owner@example.com", active=True))
    r = client.post("/api/auth/login", json={"email": "owner@example.com", "password": PASSWORD}, headers=ORIGIN)
    assert r.status_code == 401
