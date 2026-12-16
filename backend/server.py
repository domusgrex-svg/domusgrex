"""ASGI entry point.

    uvicorn backend.server:app

The application is built by :func:`backend.app.create_app`; this module only
re-exports the instance so the conventional ``server:app`` target keeps working.
Importing it performs no database work — the engine and schema are created in
the app lifespan.
"""

from __future__ import annotations

from backend.app import create_app

app = create_app()

__all__ = ["app"]
