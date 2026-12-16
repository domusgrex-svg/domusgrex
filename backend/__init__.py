"""DomusGrex backend package."""

from __future__ import annotations

__all__ = ["app"]


def __getattr__(name: str):
    # Lazily construct the ASGI app so importing the package never touches a DB.
    if name == "app":
        from backend.app import create_app

        instance = create_app()
        globals()["app"] = instance
        return instance
    raise AttributeError(name)
