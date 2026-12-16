"""Same-origin proxy for managed Neon Auth.

Browsers only talk to this app; this handler forwards the call upstream and
relays the response. Two things matter for correctness:

* ``Set-Cookie`` is a multi-valued header. Starlette's ``Response.headers`` is a
  mapping and would collapse duplicates, so the cookies are appended to the raw
  header list instead.
* Upstream cookies are scoped to the auth host and its path. Each cookie is
  rewritten to a host-only cookie with ``Path=/`` so the browser returns it to
  this application (and to ``/api`` calls) rather than to a foreign domain.
"""

from __future__ import annotations

import logging
from urllib.parse import urlsplit

import httpx
from fastapi import APIRouter, HTTPException, Request
from fastapi.responses import Response

from backend.security import is_sensitive_path

logger = logging.getLogger("domusgrex.authproxy")

UPSTREAM_TIMEOUT = 15.0
MAX_BODY = 128 * 1024
FORWARD_REQUEST_HEADERS = frozenset(
    {"cookie", "origin", "referer", "content-type", "accept", "accept-language", "user-agent", "x-requested-with"}
)
FORWARD_RESPONSE_HEADERS = frozenset({"content-type", "location", "cache-control", "pragma", "vary", "expires"})
DROPPED_COOKIE_ATTRIBUTES = ("domain", "path", "secure", "httponly", "samesite", "max-age", "expires", "partitioned")


def _safe_path(path: str) -> bool:
    if not path or path.startswith("/") or "\\" in path or "\x00" in path:
        return False
    return ".." not in path.split("/")


def rewrite_set_cookie(raw: str, *, secure: bool) -> str | None:
    """Re-scope one upstream cookie to this origin with ``Path=/``.

    Returns None when the cookie cannot be expressed safely.
    """
    parts = [segment.strip() for segment in raw.split(";")]
    parts = [segment for segment in parts if segment]
    if not parts or "=" not in parts[0]:
        return None
    name, _, value = parts[0].partition("=")
    if not name.strip():
        return None

    attributes: dict[str, str] = {}
    flags: list[str] = []
    for segment in parts[1:]:
        key, _, attr_value = segment.partition("=")
        key = key.strip().lower()
        if key in DROPPED_COOKIE_ATTRIBUTES:
            attributes[key] = attr_value.strip()
            continue
        flags.append(segment)

    rebuilt = [f"{name.strip()}={value}"]
    rebuilt.append("Path=/")
    # A domain attribute from the upstream host must never survive; the cookie
    # becomes host-only for whichever public origin served this request.
    if not secure:
        # Browsers reject SameSite=None without Secure, so degrade transparently
        # when the deployment is served over plain HTTP (local sandbox).
        samesite = attributes.get("samesite", "").lower()
        if samesite == "none":
            rebuilt.append("SameSite=Lax")
        elif attributes.get("samesite"):
            rebuilt.append(f"SameSite={attributes['samesite']}")
    else:
        rebuilt.append("Secure")
        if attributes.get("samesite"):
            rebuilt.append(f"SameSite={attributes['samesite']}")
    if "httponly" in attributes:
        rebuilt.append("HttpOnly")
    if "partitioned" in attributes and secure:
        rebuilt.append("Partitioned")
    # Explicit expiry attributes are preserved verbatim.
    for key in ("max-age", "expires"):
        if key in attributes:
            rebuilt.append(f"{key.capitalize() if key == 'max-age' else 'Expires'}={attributes[key]}")
    rebuilt.extend(flags)
    return "; ".join(rebuilt)


def _is_secure_request(request: Request) -> bool:
    if request.url.scheme == "https":
        return True
    forwarded = (request.headers.get("x-forwarded-proto") or "").split(",")[0].strip().lower()
    return forwarded == "https"


def build_auth_proxy_router(auth_base_url: str | None) -> APIRouter:
    router = APIRouter(prefix="/api/neon-auth")
    base = (auth_base_url or "").rstrip("/")

    @router.api_route(
        "/{path:path}",
        methods=["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"],
        include_in_schema=False,
    )
    async def proxy(request: Request, path: str):
        if not base:
            raise HTTPException(status_code=503, detail="Authentication is not configured.")
        if not _safe_path(path):
            raise HTTPException(status_code=400, detail="Invalid authentication path.")
        if request.method not in ("GET", "HEAD", "OPTIONS") and is_sensitive_path(f"/api/neon-auth/{path}"):
            # Cross-site form posts must never reach the auth service.
            if (request.headers.get("sec-fetch-site") or "").lower() == "cross-site":
                raise HTTPException(status_code=403, detail="Cross-site request rejected.")

        body = await request.body()
        if len(body) > MAX_BODY:
            raise HTTPException(status_code=413, detail="Authentication request is too large.")

        headers = {
            key: value for key, value in request.headers.items() if key.lower() in FORWARD_REQUEST_HEADERS
        }
        url = f"{base}/{path}"

        try:
            async with httpx.AsyncClient(timeout=UPSTREAM_TIMEOUT, follow_redirects=False) as client:
                upstream = await client.request(
                    request.method,
                    url,
                    headers=headers,
                    content=body,
                    params=request.query_params.multi_items(),
                )
        except httpx.HTTPError:
            # Log shape only: the upstream URL is configuration, not diagnostics.
            logger.warning("managed auth proxy transport failure on %s", path.split("/")[0][:40])
            raise HTTPException(status_code=503, detail="Sign-in is temporarily unavailable. Please try again.") from None

        content = upstream.content
        response = Response(content=content, status_code=upstream.status_code)
        secure = _is_secure_request(request)

        for key, value in upstream.headers.multi_items():
            lowered = key.lower()
            if lowered == "set-cookie":
                rewritten = rewrite_set_cookie(value, secure=secure)
                if rewritten:
                    response.headers.append("set-cookie", rewritten)
            elif lowered in FORWARD_RESPONSE_HEADERS:
                if lowered == "location":
                    value = _rewrite_location(value, base)
                response.headers.append(key, value)

        response.headers["Cache-Control"] = "no-store"
        response.headers["X-Content-Type-Options"] = "nosniff"
        return response

    return router


def _rewrite_location(value: str, base: str) -> str:
    """Keep upstream redirects inside the proxy path instead of leaking the host."""
    upstream = urlsplit(base)
    target = urlsplit(value)
    if target.netloc and target.netloc != upstream.netloc:
        return "/api/neon-auth"
    prefix = upstream.path.rstrip("/")
    path = target.path
    if prefix and path.startswith(prefix):
        path = path[len(prefix):]
    rewritten = "/api/neon-auth" + (path if path.startswith("/") else f"/{path}")
    if target.query:
        rewritten = f"{rewritten}?{target.query}"
    return rewritten
