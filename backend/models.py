"""SQLAlchemy models for the DomusGrex API.

Every table is namespaced with the ``dg_`` prefix. No table is ever dropped or truncated by
application code.
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    BigInteger,
    Boolean,
    DateTime,
    Index,
    Integer,
    String,
    Text,
)
from sqlalchemy.orm import Mapped, mapped_column

from backend.db import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def as_utc(value: datetime | None) -> datetime | None:
    """Normalise a stored timestamp to an aware UTC value (SQLite stores naive)."""
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


def iso(value: datetime | None) -> str | None:
    normalised = as_utc(value)
    return normalised.isoformat() if normalised else None


class ContactSubmission(Base):
    __tablename__ = "dg_contact_submissions"

    id: Mapped[str] = mapped_column(String(64), primary_key=True, default=lambda: uuid4().hex)
    # Source identity from the legacy MongoDB export (24-char ObjectId hex).
    source_id: Mapped[str | None] = mapped_column(String(128), unique=True, nullable=True)
    source_system: Mapped[str | None] = mapped_column(String(64), nullable=True)

    category: Mapped[str] = mapped_column(String(32), nullable=False)
    platform: Mapped[str | None] = mapped_column(String(32), nullable=True)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    email: Mapped[str] = mapped_column(String(320), nullable=False)
    organization: Mapped[str | None] = mapped_column(String(160), nullable=True)
    message: Mapped[str] = mapped_column(Text, nullable=False)

    consent: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)
    consent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    policy_version: Mapped[str | None] = mapped_column(String(64), nullable=True)

    fingerprint: Mapped[str | None] = mapped_column(String(64), nullable=True)
    started_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    __table_args__ = (
        Index("ix_dg_contact_submissions_created_at", "created_at"),
        Index("ix_dg_contact_submissions_category", "category"),
    )

    def to_public(self) -> dict:
        return {
            "id": self.id,
            "category": self.category,
            "platform": self.platform,
            "name": self.name,
            "email": self.email,
            "organization": self.organization,
            "message": self.message,
            "consent": bool(self.consent),
            "consent_at": iso(self.consent_at),
            "policy_version": self.policy_version,
            "fingerprint": self.fingerprint,
            "started_at": iso(self.started_at),
            "created_at": iso(self.created_at),
            "source_id": self.source_id,
        }


class AdminAccess(Base):
    """Explicit administrator allowlist keyed by email."""

    __tablename__ = "dg_admin_access"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(320), nullable=False, unique=True)
    user_id: Mapped[str | None] = mapped_column(String(128), nullable=True)
    active: Mapped[bool] = mapped_column(Boolean, nullable=False, default=True)
    note: Mapped[str | None] = mapped_column(String(200), nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )


class AdminCredential(Base):
    """Password for an administrator email (scrypt, see backend/local_auth.py)."""

    __tablename__ = "dg_admin_credentials"

    email: Mapped[str] = mapped_column(String(320), primary_key=True)
    name: Mapped[str | None] = mapped_column(String(120), nullable=True)
    password_hash: Mapped[str] = mapped_column(String(300), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )


class AdminSession(Base):
    """Signed-in admin sessions; only the SHA-256 of the cookie token is stored."""

    __tablename__ = "dg_admin_sessions"

    token_hash: Mapped[str] = mapped_column(String(64), primary_key=True)
    email: Mapped[str] = mapped_column(String(320), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    expires_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = (Index("ix_dg_admin_sessions_email", "email"),)


class RateLimit(Base):
    """Fixed-window counters for abuse protection, one row per bucket.

    Windows use epoch seconds so a single atomic upsert can express the reset
    and increment on both Postgres and SQLite.
    """

    __tablename__ = "dg_rate_limits"

    bucket: Mapped[str] = mapped_column(String(128), primary_key=True)
    window_start_epoch: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)
    count: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    updated_at: Mapped[int] = mapped_column(BigInteger, nullable=False, default=0)

    __table_args__ = (Index("ix_dg_rate_limits_window", "window_start_epoch"),)


class MigrationRun(Base):
    __tablename__ = "dg_migration_runs"

    id: Mapped[str] = mapped_column(String(32), primary_key=True, default=lambda: uuid4().hex)
    source_label: Mapped[str] = mapped_column(String(200), nullable=False)
    mode: Mapped[str] = mapped_column(String(16), nullable=False)  # dry-run | apply
    status: Mapped[str] = mapped_column(String(16), nullable=False, default="running")
    actor: Mapped[str | None] = mapped_column(String(200), nullable=True)
    documents_seen: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    imported: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    unchanged: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    skipped: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    failed: Mapped[int] = mapped_column(Integer, nullable=False, default=0)
    notes: Mapped[str | None] = mapped_column(String(500), nullable=True)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)
    finished_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)


class MigrationRecord(Base):
    """Per-source-document bookkeeping so re-imports stay idempotent."""

    __tablename__ = "dg_migration_records"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    source_collection: Mapped[str] = mapped_column(String(64), nullable=False)
    source_id: Mapped[str] = mapped_column(String(128), nullable=False)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(String(16), nullable=False)  # imported | unchanged | skipped
    target_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    reason: Mapped[str | None] = mapped_column(String(200), nullable=True)
    run_id: Mapped[str | None] = mapped_column(String(32), nullable=True)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=utcnow, onupdate=utcnow
    )

    __table_args__ = (
        Index("ix_dg_migration_records_source", "source_collection", "source_id", unique=True),
    )
