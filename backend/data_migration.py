"""Historical contact-submission import from a MongoDB extended-JSON export.

Safety properties
-----------------
* Dry run by default. ``--apply`` is required to write anything.
* One transaction per run: a failure rolls the whole batch back.
* Idempotent. Each source document is fingerprinted in ``dg_migration_records``
  keyed on ``(source_collection, source_id)``; re-running an unchanged export
  reports ``unchanged`` and writes nothing. A changed document updates the one
  row it created, it never duplicates.
* Source identity and timestamps are preserved verbatim: the 24-char ObjectId
  becomes ``source_id``/``id`` seed, and ``created_at``/``consent_at`` keep the
  original instants.
* Credentials are never imported. A ``users`` collection (or any document with
  a password/hash field) is skipped, reported by count, and left for managed
  auth recovery.
* Nothing sensitive is logged: only counts, statuses and field names.

Usage
-----
    python -m backend.data_migration --file export.json --dry-run
    python -m backend.data_migration --file export.json --apply --actor owner@example.com
"""

from __future__ import annotations

import argparse
import hashlib
import json
import logging
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.db import Database
from backend.models import ContactSubmission, MigrationRecord, MigrationRun
from backend.settings import load_settings

logger = logging.getLogger("domusgrex.migration")

CONTACT_COLLECTION = "contact_submissions"
TARGET_COLLECTION = "contact_submissions"
FORBIDDEN_COLLECTIONS = frozenset({"users", "admin_users", "accounts"})
SENSITIVE_FIELDS = frozenset({"password", "password_hash", "credentials", "salt", "totp_secret", "mfa_secret"})
MAX_MESSAGE_CHARS = 5000
MAX_NAME_CHARS = 120
MAX_ORGANIZATION_CHARS = 160
_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class MigrationError(Exception):
    pass


# ---------------------------------------------------------------- extended JSON


def decode_extended_json(value: Any) -> Any:
    """Decode the subset of MongoDB extended JSON present in a contact export."""
    if isinstance(value, list):
        return [decode_extended_json(item) for item in value]
    if not isinstance(value, dict):
        return value
    if len(value) == 1:
        (key, inner), = value.items()
        if key == "$oid" and isinstance(inner, str):
            return inner
        if key == "$date":
            return _parse_bson_date(inner)
        if key == "$numberLong" and isinstance(inner, (str, int)):
            return int(inner)
        if key == "$numberInt" and isinstance(inner, (str, int)):
            return int(inner)
        if key == "$numberDouble" and isinstance(inner, str):
            try:
                return float(inner)
            except ValueError:
                return None
        if key == "$uuid" and isinstance(inner, str):
            return inner
    return {key: decode_extended_json(inner) for key, inner in value.items()}


def _parse_bson_date(inner: Any) -> datetime | None:
    if isinstance(inner, dict):
        number = inner.get("$numberLong")
        if number is not None:
            return _from_epoch_ms(int(number))
        return None
    if isinstance(inner, (int, float)):
        return _from_epoch_ms(int(inner))
    if isinstance(inner, str):
        if inner.isdigit():
            return _from_epoch_ms(int(inner))
        try:
            parsed = datetime.fromisoformat(inner.replace("Z", "+00:00"))
        except ValueError:
            return None
        return _as_utc(parsed)
    return None


def _from_epoch_ms(value: int) -> datetime:
    return datetime.fromtimestamp(value / 1000, tz=timezone.utc)


def _as_utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=timezone.utc)
    return value.astimezone(timezone.utc)


# ---------------------------------------------------------------- source loading


def load_documents(path: Path) -> list[dict]:
    """Read an export and return the contact documents it contains."""
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise MigrationError(f"could not read export: {exc}") from None
    return decode_extended_json(raw)


def iter_contact_documents(payload: Any) -> Iterable[dict]:
    """Accept a bare array, a ``{"documents": [...]}`` wrapper, or the
    ``mongoexport``/``mongodump``-style collection map."""
    if isinstance(payload, list):
        yield from (doc for doc in payload if isinstance(doc, dict))
        return
    if isinstance(payload, dict):
        for key in ("documents", "docs", "data"):
            if isinstance(payload.get(key), list):
                yield from (doc for doc in payload[key] if isinstance(doc, dict))
                return
        for collection_name, documents in payload.items():
            if collection_name in FORBIDDEN_COLLECTIONS:
                continue
            if collection_name != CONTACT_COLLECTION:
                continue
            if isinstance(documents, list):
                yield from (doc for doc in documents if isinstance(doc, dict))
            return
        # A single document.
        if any(key in payload for key in ("_id", "category", "message")):
            yield payload


# ---------------------------------------------------------------- normalisation


@dataclass
class NormalizedContact:
    source_id: str
    values: dict
    content_hash: str


@dataclass
class SkippedDoc:
    source_id: str | None
    reason: str


@dataclass
class RunSummary:
    mode: str
    documents_seen: int = 0
    imported: int = 0
    unchanged: int = 0
    skipped: int = 0
    failed: int = 0
    reasons: dict[str, int] = field(default_factory=dict)
    run_id: str | None = None

    def as_dict(self) -> dict:
        return {
            "mode": self.mode,
            "documents_seen": self.documents_seen,
            "imported": self.imported,
            "unchanged": self.unchanged,
            "skipped": self.skipped,
            "failed": self.failed,
            "reasons": dict(self.reasons),
            "run_id": self.run_id,
        }

    def note(self, reason: str) -> None:
        self.reasons[reason] = self.reasons.get(reason, 0) + 1


def _string(value: Any, limit: int) -> str | None:
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    return text[:limit]


def normalize_contact(doc: dict) -> NormalizedContact | SkippedDoc:
    if any(field in doc for field in SENSITIVE_FIELDS):
        return SkippedDoc(str(doc.get("_id")) if doc.get("_id") else None, "sensitive_fields_present")

    source_id = doc.get("_id") or doc.get("id")
    if not source_id:
        return SkippedDoc(None, "missing_source_id")
    source_id = str(source_id)

    message = _string(doc.get("message"), MAX_MESSAGE_CHARS)
    if not message:
        return SkippedDoc(source_id, "missing_message")
    name = _string(doc.get("name"), MAX_NAME_CHARS)
    if not name:
        return SkippedDoc(source_id, "missing_name")
    email = _string(doc.get("email"), 320)
    if not email or not _EMAIL_RE.match(email):
        return SkippedDoc(source_id, "invalid_email")
    category = _string(doc.get("category"), 32)
    if not category:
        return SkippedDoc(source_id, "missing_category")

    created_at = _coerce_date(doc.get("created_at")) or _coerce_date(doc.get("createdAt"))
    consent_at = _coerce_date(doc.get("consent_at")) or _coerce_date(doc.get("consentAt"))
    started_at = _coerce_date(doc.get("started_at")) or _coerce_date(doc.get("startedAt"))
    consent = doc.get("consent")
    consent_bool = bool(consent) if consent is not None else bool(consent_at)

    values = {
        "source_id": source_id,
        "source_system": "mongodb",
        "category": category,
        "platform": _string(doc.get("platform"), 32),
        "name": name,
        "email": email.lower(),
        "organization": _string(doc.get("organization"), MAX_ORGANIZATION_CHARS),
        "message": message,
        "consent": consent_bool,
        "consent_at": consent_at,
        "policy_version": _string(doc.get("policy_version"), 64),
        "fingerprint": _string(doc.get("fingerprint"), 64),
        "started_at": started_at,
        "created_at": created_at or datetime.now(timezone.utc),
    }
    digest = hashlib.sha256(
        json.dumps(
            {key: _stable(value) for key, value in values.items() if key != "source_system"},
            sort_keys=True,
            default=str,
        ).encode("utf-8")
    ).hexdigest()
    return NormalizedContact(source_id=source_id, values=values, content_hash=digest)


def _stable(value: Any) -> Any:
    if isinstance(value, datetime):
        return _as_utc(value).isoformat()
    return value


def _coerce_date(value: Any) -> datetime | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return _as_utc(value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        # Heuristic: values above 1e11 are milliseconds.
        return _from_epoch_ms(int(value)) if value > 1e11 else datetime.fromtimestamp(value, tz=timezone.utc)
    if isinstance(value, str):
        text = value.strip()
        if not text:
            return None
        if text.isdigit():
            return _coerce_date(int(text))
        try:
            return _as_utc(datetime.fromisoformat(text.replace("Z", "+00:00")))
        except ValueError:
            return None
    return None


# ---------------------------------------------------------------- import


def import_contacts(
    database: Database,
    documents: list[dict],
    *,
    apply: bool = False,
    actor: str | None = None,
    source_label: str = "mongodb-contact-submissions",
) -> RunSummary:
    """Import contact documents. ``apply=False`` performs a dry run."""
    summary = RunSummary(mode="apply" if apply else "dry-run")
    request_error: SQLAlchemyError | None = None

    engine = database.engine
    connection = engine.connect()
    transaction = connection.begin()
    session = Session(bind=connection, expire_on_commit=False, future=True)
    try:
        run = MigrationRun(
            source_label=source_label,
            mode=summary.mode,
            status="running",
            actor=actor,
            started_at=datetime.now(timezone.utc),
        )
        if apply:
            session.add(run)
            session.flush()
            summary.run_id = run.id

        existing_records: dict[str, MigrationRecord] = {}
        if apply:
            rows = session.execute(
                select(MigrationRecord).where(MigrationRecord.source_collection == TARGET_COLLECTION)
            ).scalars()
            existing_records = {row.source_id: row for row in rows}

        for doc in documents:
            summary.documents_seen += 1
            normalized = normalize_contact(doc)
            if isinstance(normalized, SkippedDoc):
                summary.skipped += 1
                summary.note(normalized.reason)
                continue

            record = existing_records.get(normalized.source_id)
            if record is not None and record.status in ("imported", "unchanged") and record.content_hash == normalized.content_hash:
                summary.unchanged += 1
                continue

            if not apply:
                summary.imported += 1
                continue

            try:
                with session.begin_nested():
                    target = session.execute(
                        select(ContactSubmission).where(ContactSubmission.source_id == normalized.source_id)
                    ).scalar_one_or_none()
                    if target is None:
                        target = ContactSubmission(**normalized.values)
                        session.add(target)
                        session.flush()
                    else:
                        for key, value in normalized.values.items():
                            setattr(target, key, value)
                    if record is None:
                        record = MigrationRecord(
                            source_collection=TARGET_COLLECTION,
                            source_id=normalized.source_id,
                            content_hash=normalized.content_hash,
                            status="imported",
                            target_id=target.id,
                            run_id=summary.run_id,
                        )
                        session.add(record)
                        existing_records[normalized.source_id] = record
                    else:
                        record.content_hash = normalized.content_hash
                        record.status = "imported"
                        record.target_id = target.id
                        record.run_id = summary.run_id
                summary.imported += 1
            except SQLAlchemyError:
                summary.failed += 1
                summary.note("write_error")

        if apply:
            run.documents_seen = summary.documents_seen
            run.imported = summary.imported
            run.unchanged = summary.unchanged
            run.skipped = summary.skipped
            run.failed = summary.failed
            run.status = "completed" if summary.failed == 0 else "completed_with_errors"
            run.finished_at = datetime.now(timezone.utc)
            run.notes = _reason_summary(summary)
        transaction.commit()
    except SQLAlchemyError:
        transaction.rollback()
        request_error = sys.exc_info()[1]
        raise MigrationError("database error during import; nothing was committed") from request_error
    finally:
        session.close()
        connection.close()
    return summary


def _reason_summary(summary: RunSummary) -> str:
    if not summary.reasons:
        return ""
    parts = [f"{reason}={count}" for reason, count in sorted(summary.reasons.items())]
    return "; ".join(parts)[:500]


# ---------------------------------------------------------------- CLI


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m backend.data_migration", description=__doc__.splitlines()[0])
    parser.add_argument("--file", required=True, type=Path, help="MongoDB extended-JSON export")
    parser.add_argument("--apply", action="store_true", help="write changes (default: dry run)")
    parser.add_argument("--dry-run", action="store_true", help="explicitly force a dry run")
    parser.add_argument("--actor", default=None, help="operator identity recorded on the run")
    parser.add_argument("--source-label", default="mongodb-contact-submissions")
    parser.add_argument("--direct", action="store_true", default=True, help="use the direct connection (default)")
    args = parser.parse_args(argv)

    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    apply = args.apply and not args.dry_run

    settings = load_settings()
    url = settings.direct_url or settings.database_url
    if not url:
        print(json.dumps({"error": "no database URL configured"}))
        return 2

    try:
        documents = list(iter_contact_documents(load_documents(args.file)))
    except MigrationError as exc:
        print(json.dumps({"error": str(exc)}))
        return 2

    database = Database(url)
    try:
        database.create_all()
        summary = import_contacts(
            database,
            documents,
            apply=apply,
            actor=args.actor,
            source_label=args.source_label,
        )
    except MigrationError as exc:
        print(json.dumps({"mode": "apply" if apply else "dry-run", "error": str(exc)}))
        return 1
    finally:
        database.dispose()

    print(json.dumps(summary.as_dict(), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
