"""Runtime configuration for the DomusGrex API.

All values are read from the process environment; nothing is logged. Connection
strings and auth endpoints are treated as secrets and must never be printed.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DEFAULT_FRONTEND_DIST = ROOT_DIR / "frontend" / "dist"

# Neon managed-Postgres connector environment for this project.
DB_URL_ENV = "DB4BFAD9D5_DATABASE_URL"
DIRECT_URL_ENV = "DB4BFAD9D5_DIRECT_URL"
NEON_AUTH_URL_ENV = "DB4BFAD9D5_NEON_AUTH_URL"

# Origins that are always trusted on top of the deployment's custom domain.
DEFAULT_TRUSTED_HOSTS = frozenset({"localhost", "127.0.0.1", "testserver"})
PROJECT_PREVIEW_ORIGIN = "https://4bfad9d5.preview.workshop.ai"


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
    neon_auth_url: str | None
    frontend_dist: Path
    trusted_origins: tuple[str, ...] = ()
    trusted_proxy_ips: tuple[str, ...] = ()
    privacy_policy_version: str = "2026-01-draft"
    contact_rate_limit: int = 5
    contact_rate_window_seconds: int = 900
    contact_min_submit_ms: int = 3000
    admin_page_size: int = 25
    admin_max_page_size: int = 100
    auth_timeout_seconds: float = 5.0
    allowed_host_suffixes: tuple[str, ...] = ("workshop.build",)
    extra: dict[str, str] = field(default_factory=dict)


def load_settings(**overrides) -> Settings:
    """Build settings from the environment, applying explicit overrides last."""
    values = {
        "database_url": os.environ.get(DB_URL_ENV) or os.environ.get("DATABASE_URL") or None,
        "direct_url": os.environ.get(DIRECT_URL_ENV) or None,
        "neon_auth_url": os.environ.get(NEON_AUTH_URL_ENV) or None,
        "frontend_dist": DEFAULT_FRONTEND_DIST,
        "trusted_origins": (PROJECT_PREVIEW_ORIGIN, *_split(os.environ.get("TRUSTED_ORIGINS"))),
        "trusted_proxy_ips": _split(os.environ.get("TRUSTED_PROXY_IPS")),
        "privacy_policy_version": os.environ.get("PRIVACY_POLICY_VERSION", "2026-01-draft"),
        "contact_rate_limit": _env_int("CONTACT_RATE_LIMIT", 5),
        "contact_rate_window_seconds": _env_int("CONTACT_RATE_WINDOW_SECONDS", 900),
        "contact_min_submit_ms": _env_int("CONTACT_MIN_SUBMIT_MS", 3000),
    }
    values.update({key: value for key, value in overrides.items() if value is not None})
    return Settings(**values)


def public_custom_domain() -> str | None:
    """Trusted public hostname for user-facing links (None in the sandbox)."""
    value = os.environ.get("WORKSHOP_CUSTOM_DOMAIN", "").strip()
    return value or None
