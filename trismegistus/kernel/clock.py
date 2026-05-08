"""Temporal primitives for replay and time-travel."""

from __future__ import annotations

from datetime import datetime, timezone


class Clock:
    def __init__(self) -> None:
        self._frozen_at: datetime | None = None

    def now(self) -> datetime:
        return self._frozen_at or datetime.now(timezone.utc)

    def freeze(self, at: datetime | None = None) -> datetime:
        self._frozen_at = at or datetime.now(timezone.utc)
        return self._frozen_at

    def resume(self) -> None:
        self._frozen_at = None
