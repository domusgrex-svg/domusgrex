"""Runtime configuration for the DomusGrex API.

All values are read from the process environment; nothing is logged. Connection
strings are treated as secrets and must never be printed.

On the Contabo VPS the environment comes from /opt/domusgrex/deploy/.env plus
deploy/docker-compose.yml (DATABASE_URL, SITE_URL).
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from urllib.parse import urlsplit

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_FRONTEND_DIST = ROOT_DIR / "frontend" / "dist"
DEFAULT_SITE_URL = "https://domusgrex.ltd"

# Origins that are always trusted on top of the public site.
DEFAULT_TRUSTED_HOSTS = frozenset({"localhost", "127.0.0.1", "testserver"})


def _split(value: str | None) -> tuple[str, ...]:
    if not value:
        return ()
    return tuple(part.strip() for part in value.split(",") if part.strip())


def _env_int(name: str, default: int) -> int:
    raw = os.environ.get(name)
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        return default


@dataclass(frozen=True)
class Settings:
    database_url: str | None
    direct_url: str | None
    neon_auth_url: str | None  # unused since the move off Neon; kept so old callers still construct Settings
    frontend_dist: Path
    trusted_origins: tuple[str, ...] = ()
    trusted_proxy_ips: tuple[str, ...] = ()
    privacy_policy_version: str = "2026-12"
    contact_rate_limit: int = 5
    contact_rate_window_seconds: int = 900
    contact_min_submit_ms: int = 3000
    admin_page_size: int = 25
    admin_max_page_size: int = 100
    auth_timeout_seconds: float = 5.0
    allowed_host_suffixes: tuple[str, ...] = ()
    extra: dict[str, str] = field(default_factory=dict)


def site_url() -> str:
    return (os.environ.get("SITE_URL") or DEFAULT_SITE_URL).rstrip("/")


def load_settings(**overrides) -> Settings:
    """Build settings from the environment, applying explicit overrides last."""
    base = site_url()
    host = urlsplit(base).hostname or "domusgrex.ltd"
    values = {
        "database_url": os.environ.get("DATABASE_URL") or None,
        "direct_url": os.environ.get("DIRECT_DATABASE_URL") or None,
        "neon_auth_url": None,
        "frontend_dist": Path(os.environ.get("FRONTEND_DIST") or DEFAULT_FRONTEND_DIST),
        "trusted_origins": (base, f"https://www.{host}", *_split(os.environ.get("TRUSTED_ORIGINS"))),
        "trusted_proxy_ips": _split(os.environ.get("TRUSTED_PROXY_IPS")),
        "privacy_policy_version": os.environ.get("PRIVACY_POLICY_VERSION", "2026-12"),
        "contact_rate_limit": _env_int("CONTACT_RATE_LIMIT", 5),
        "contact_rate_window_seconds": _env_int("CONTACT_RATE_WINDOW_SECONDS", 900),
        "contact_min_submit_ms": _env_int("CONTACT_MIN_SUBMIT_MS", 3000),
    }
    values.update({key: value for key, value in overrides.items() if value is not None})
    return Settings(**values)


def public_custom_domain() -> str | None:
    """Public hostname for user-facing links and origin checks."""
    return urlsplit(site_url()).hostname
