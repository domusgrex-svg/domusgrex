"""Request/response models.

The contact payload keeps the legacy policy semantics: fixed category and
platform vocabularies, consent required, honeypot field, and a minimum
time-on-form signal. ``started_at`` supersedes the legacy ``elapsed_ms`` while
both remain accepted so an older client keeps working.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

VALID_CATEGORIES = {"general", "demo", "partnership", "press", "platform-support", "privacy"}
VALID_PLATFORMS = {"myprofile", "mayordomo", "edomo", "edomii", "opsdomo", "domiq", "rimrod"}


def _parse_instant(value: Any) -> datetime | None:
    """Accept ISO-8601 strings or epoch milliseconds/seconds from the browser."""
    if value is None or value == "":
        return None
    if isinstance(value, datetime):
        parsed = value
    elif isinstance(value, bool):
        return None
    elif isinstance(value, (int, float)):
        seconds = value / 1000 if value > 1e11 else value
        parsed = datetime.fromtimestamp(seconds, tz=timezone.utc)
    elif isinstance(value, str):
        text = value.strip()
        if text.isdigit():
            return _parse_instant(int(text))
        try:
            parsed = datetime.fromisoformat(text.replace("Z", "+00:00"))
        except ValueError:
            raise ValueError("started_at must be an ISO-8601 timestamp") from None
    else:
        raise ValueError("started_at must be an ISO-8601 timestamp")
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


class ContactInput(BaseModel):
    model_config = ConfigDict(extra="ignore")

    category: str
    platform: str | None = None
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    organization: str | None = Field(default=None, max_length=160)
    message: str = Field(min_length=10, max_length=5000)
    consent: bool
    website: str = Field(default="", max_length=200)  # honeypot, must stay empty
    started_at: datetime | None = None
    elapsed_ms: int | None = Field(default=None, ge=0)  # legacy client signal

    @field_validator("started_at", mode="before")
    @classmethod
    def _coerce_started_at(cls, value: Any) -> Any:
        return _parse_instant(value)

    @field_validator("category", "platform", mode="before")
    @classmethod
    def _strip(cls, value: Any) -> Any:
        return value.strip() if isinstance(value, str) else value


class SubmissionQuery(BaseModel):
    model_config = ConfigDict(extra="ignore")

    page: int = Field(default=1, ge=1, le=10_000)
    page_size: int = Field(default=25, ge=1, le=100)
    category: str | None = None


class SessionUserOut(BaseModel):
    id: str
    email: str
    name: str
