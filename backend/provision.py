"""Administrator provisioning and database bootstrap (operator-invoked only).

There is deliberately no HTTP endpoint that grants administrator access. The
owner is provisioned by an operator command with the email supplied explicitly:

    python -m backend.provision grant --email owner@example.com
    python -m backend.provision set-password --email owner@example.com   # password on stdin

The callable below is the supported contract for an in-process caller, e.g. a
root startup hook that already has the owner email from configuration:

    from backend.provision import grant_admin
    grant_admin(database, "owner@example.com")

Schema creation reuses ``Base.metadata.create_all`` which only issues
``CREATE TABLE IF NOT EXISTS``-style DDL for missing objects. It never drops,
truncates or rewrites existing rows.
"""

from __future__ import annotations

import argparse
import logging
import os
import sys
from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

from backend.db import Database
from backend.models import AdminAccess, AdminCredential
from backend.settings import Settings, load_settings

logger = logging.getLogger("domusgrex.provision")


def normalize_email(email: str) -> str:
    return email.strip().lower()


def grant_admin(session: Session, email: str, *, user_id: str | None = None, note: str | None = None) -> AdminAccess:
    """Idempotently add or reactivate an allowlisted administrator.

    Reactivating an existing inactive row is an update, not a new grant, so the
    function is safe to call from a startup hook on every boot.
    """
    normalized = normalize_email(email)
    if "@" not in normalized:
        raise ValueError("a valid administrator email is required")
    row = session.execute(select(AdminAccess).where(AdminAccess.email == normalized)).scalar_one_or_none()
    now = datetime.now(timezone.utc)
    if row is None:
        row = AdminAccess(email=normalized, user_id=user_id, active=True, note=note, created_at=now, updated_at=now)
        session.add(row)
    else:
        row.active = True
        row.user_id = user_id or row.user_id
        row.note = note or row.note
        row.updated_at = now
    session.commit()
    return row


def set_password(session: Session, email: str, password: str, *, name: str | None = None) -> None:
    """Allowlist the email (if needed) and set its sign-in password. Ends its other sessions."""
    from sqlalchemy import delete

    from backend.local_auth import hash_password, password_problem
    from backend.models import AdminSession

    problem = password_problem(password)
    if problem:
        raise ValueError(problem)
    normalized = normalize_email(email)
    grant_admin(session, normalized)
    cred = session.get(AdminCredential, normalized)
    if cred is None:
        cred = AdminCredential(email=normalized, password_hash=hash_password(password), name=name)
        session.add(cred)
    else:
        cred.password_hash = hash_password(password)
        cred.name = name or cred.name
        cred.updated_at = datetime.now(timezone.utc)
    session.execute(delete(AdminSession).where(AdminSession.email == normalized))
    session.commit()


def revoke_admin(session: Session, email: str) -> bool:
    row = session.execute(
        select(AdminAccess).where(AdminAccess.email == normalize_email(email))
    ).scalar_one_or_none()
    if row is None:
        return False
    row.active = False
    row.updated_at = datetime.now(timezone.utc)
    session.commit()
    return True


def list_admins(session: Session) -> list[dict]:
    rows = session.execute(select(AdminAccess).order_by(AdminAccess.email)).scalars().all()
    return [
        {
            "email": row.email,
            "user_id": row.user_id,
            "active": bool(row.active),
            "note": row.note,
            "created_at": row.created_at.isoformat() if row.created_at else None,
        }
        for row in rows
    ]


def _database_from_settings(settings: Settings, use_direct: bool) -> Database:
    url = settings.direct_url if use_direct and settings.direct_url else settings.database_url
    if not url:
        raise SystemExit("No database URL configured (DATABASE_URL).")
    return Database(url)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="python -m backend.provision", description="DomusGrex admin provisioning")
    sub = parser.add_subparsers(dest="command", required=True)

    grant = sub.add_parser("grant", help="allowlist an administrator email")
    grant.add_argument("--email", default=os.environ.get("DOMUSGREX_ADMIN_EMAIL"))
    grant.add_argument("--user-id", default=None, help="optional managed auth user id")
    grant.add_argument("--note", default=None)
    grant.add_argument("--direct", action="store_true", help="use the direct (migration) connection")

    revoke = sub.add_parser("revoke", help="deactivate an administrator email")
    revoke.add_argument("--email", required=True)
    revoke.add_argument("--direct", action="store_true")

    setpw = sub.add_parser("set-password", help="set an admin's sign-in password (read from stdin)")
    setpw.add_argument("--email", required=True)
    setpw.add_argument("--name", default=None)

    listing = sub.add_parser("list", help="list allowlisted administrators")

    init = sub.add_parser("init-schema", help="create missing tables (never destructive)")

    args = parser.parse_args(argv)
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    settings = load_settings()

    if args.command == "init-schema":
        database = _database_from_settings(settings, use_direct=True)
        try:
            database.create_all()
        finally:
            database.dispose()
        logger.info("schema objects verified")
        return 0

    database = _database_from_settings(settings, use_direct=getattr(args, "direct", False))
    try:
        database.create_all()
        session = database.session_factory()
        try:
            if args.command == "grant":
                if not args.email:
                    parser.error("grant requires --email (or DOMUSGREX_ADMIN_EMAIL)")
                row = grant_admin(session, args.email, user_id=args.user_id, note=args.note)
                logger.info("administrator allowlisted: %s", row.email)
            elif args.command == "set-password":
                password = sys.stdin.readline().rstrip("\r\n")
                try:
                    set_password(session, args.email, password, name=args.name)
                except ValueError as exc:
                    logger.error("password not set: %s", exc)
                    return 2
                logger.info("password set for %s (other sessions signed out)", normalize_email(args.email))
            elif args.command == "revoke":
                ok = revoke_admin(session, args.email)
                logger.info("administrator %s: %s", args.email, "revoked" if ok else "not present")
            else:
                for entry in list_admins(session):
                    print(f"{entry['email']}\tactive={entry['active']}\tuser_id={entry['user_id'] or '-'}")
        finally:
            session.close()
    except SQLAlchemyError as exc:
        logger.error("provisioning failed: %s", type(exc).__name__)
        return 1
    finally:
        database.dispose()
    return 0


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
