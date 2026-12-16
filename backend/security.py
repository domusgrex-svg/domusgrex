"""Request hardening: client identity, origin validation and rate limiting.

Client identity deliberately ignores forwarding headers unless the immediate
peer is explicitly configured as a trusted proxy, so a caller cannot choose its
own throttle bucket by spamming ``X-Forwarded-For``.
"""

from __future__ import annotations

import hashlib
import ipaddress
import logging
from datetime import datetime, timezone
from urllib.parse import urlsplit

from fastapi import Request
from sqlalchemy import text
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.settings import Settings, public_custom_domain

logger = logging.getLogger(__name__)

SAFE_METHODS = frozenset({"GET", "HEAD", "OPTIONS"})
# Loopback peers can only be the local edge proxy, so their forwarding headers
# are meaningful. Anything else must be listed in TRUSTED_PROXY_IPS.
LOOPBACK_PEERS = frozenset({"127.0.0.1", "::1", "localhost"})
LOOPBACK_HOSTS = frozenset({"localhost", "127.0.0.1", "::1"})
# A direct caller (the test transport) must never be able to pick its own IP.
DIRECT_PEERS = frozenset({"testclient", "unknown"})
SENSITIVE_PREFIXES = ("/api/admin", "/api/auth", "/api/neon-auth")
# Ordered by trustworthiness: edge-set address first, then the entry the nearest
# proxy appended to X-Forwarded-For (never the client-controlled leftmost one).
ADDRESS_HEADERS = ("cf-connecting-ip", "x-real-ip")


def _is_trusted_proxy(peer: str, settings: Settings) -> bool:
    configured = settings.trusted_proxy_ips
    if "*" in configured or peer in configured:
        return True
    if peer in DIRECT_PEERS:
        return False
    if peer in LOOPBACK_PEERS:
        return True
    try:
        addr = ipaddress.ip_address(peer)
    except ValueError:
        return False
    for entry in configured:
        try:
            if addr in ipaddress.ip_network(entry, strict=False):
                return True
        except ValueError:
            continue
    return False


def client_ip(request: Request, settings: Settings) -> str:
    peer = request.client.host if request.client else "unknown"
    if not _is_trusted_proxy(peer, settings):
        return peer
    for header in ADDRESS_HEADERS:
        raw = request.headers.get(header)
        if raw:
            try:
                return str(ipaddress.ip_address(raw.split(",")[0].strip()))
            except ValueError:
                continue
    forwarded = request.headers.get("x-forwarded-for")
    if forwarded:
        # Rightmost entry is the one appended by the closest trusted proxy.
        candidate = forwarded.rsplit(",", 1)[-1].strip()
        try:
            return str(ipaddress.ip_address(candidate))
        except ValueError:
            pass
    return peer


def client_bucket(request: Request, settings: Settings, scope: str) -> str:
    """Anonymous, stable bucket key (no raw address stored)."""
    digest = hashlib.sha256(client_ip(request, settings).encode("utf-8")).hexdigest()[:32]
    return f"{scope}:{digest}"


def fingerprint(request: Request, settings: Settings) -> str:
    """Mirrors the legacy submission fingerprint (client + user agent), truncated."""
    raw = f"{client_ip(request, settings)}|{request.headers.get('user-agent', '')}"
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


def hit_rate_limit(
    session: Session,
    bucket: str,
    limit: int,
    window_seconds: int,
    now: datetime | None = None,
) -> bool:
    """Atomically increment a fixed-window counter; False when the limit is hit.

    A single upsert keeps concurrent submissions from racing past the limit on
    both Postgres and SQLite (the latter supports ``ON CONFLICT ... RETURNING``).
    """
    current = now or datetime.now(timezone.utc)
    epoch = int(current.timestamp())
    window_start = epoch - window_seconds
    statement = text(
        """
        INSERT INTO dg_rate_limits (bucket, window_start_epoch, count, updated_at)
        VALUES (:bucket, :epoch, 1, :epoch)
        ON CONFLICT (bucket) DO UPDATE SET
            count = CASE
                WHEN dg_rate_limits.window_start_epoch <= :window_start THEN 1
                ELSE dg_rate_limits.count + 1
            END,
            window_start_epoch = CASE
                WHEN dg_rate_limits.window_start_epoch <= :window_start THEN :epoch
                ELSE dg_rate_limits.window_start_epoch
            END,
            updated_at = :epoch
        RETURNING count
        """
    )
    params = {"bucket": bucket, "epoch": epoch, "window_start": window_start}
    result = session.execute(statement, params).scalar_one()
    return int(result) <= limit


def purge_old_rate_limits(session: Session, older_than_seconds: int = 86_400) -> int:
    cutoff = int(datetime.now(timezone.utc).timestamp()) - older_than_seconds
    try:
        result = session.execute(
            text("DELETE FROM dg_rate_limits WHERE window_start_epoch < :cutoff"),
            {"cutoff": cutoff},
        )
        return result.rowcount or 0
    except SQLAlchemyError:
        return 0


def _origin_host(origin: str) -> str | None:
    try:
        parsed = urlsplit(origin)
    except ValueError:
        return None
    if parsed.scheme not in ("http", "https") or not parsed.hostname:
        return None
    return parsed.hostname.lower()


def is_trusted_origin(origin: str | None, settings: Settings) -> bool:
    """Validate an Origin/Referer against trusted configuration.

    Never derives trust from the incoming Host header.
    """
    if not origin:
        return False
    host = _origin_host(origin)
    if not host:
        return False
    if host in LOOPBACK_HOSTS:
        return True
    custom = public_custom_domain()
    if custom:
        custom_host = custom.split(":")[0].lower()
        if host == custom_host or host == f"www.{custom_host}":
            return True
    for allowed in settings.trusted_origins:
        if _origin_host(allowed) == host:
            return True
    for suffix in settings.allowed_host_suffixes:
        if host == suffix or host.endswith(f".{suffix}"):
            return True
    return False


def request_origin(request: Request) -> str | None:
    origin = request.headers.get("origin")
    if origin and origin != "null":
        return origin
    referer = request.headers.get("referer")
    if referer:
        parts = urlsplit(referer)
        if parts.scheme and parts.netloc:
            return f"{parts.scheme}://{parts.netloc}"
    return None


def is_sensitive_path(path: str) -> bool:
    return any(path == prefix or path.startswith(f"{prefix}/") for prefix in SENSITIVE_PREFIXES)


def origin_check_failure(request: Request, settings: Settings) -> str | None:
    """Return a rejection reason, or None when the request is acceptable."""
    if request.method in SAFE_METHODS:
        return None
    path = request.url.path
    if not path.startswith("/api"):
        return None
    origin = request_origin(request)
    fetch_site = (request.headers.get("sec-fetch-site") or "").lower()
    if fetch_site == "cross-site":
        return "Cross-site request rejected."
    if origin is None:
        # Public form posts (curl/older clients) are allowed; privileged calls are not.
        return "Origin header required." if is_sensitive_path(path) else None
    if not is_trusted_origin(origin, settings):
        return "Request origin is not allowed."
    return None
