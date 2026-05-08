"""Event bus used by every HERMES subsystem."""

from __future__ import annotations

import inspect
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Awaitable, Callable
from uuid import uuid4

EventHandler = Callable[["Event"], Any | Awaitable[Any]]


@dataclass(frozen=True)
class Event:
    type: str
    data: dict[str, Any]
    id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    source: str = "kernel"


class EventBus:
    def __init__(self) -> None:
        self._subscribers: dict[str, list[EventHandler]] = defaultdict(list)
        self.history: list[Event] = []

    def subscribe(self, event_type: str, handler: EventHandler) -> None:
        self._subscribers[event_type].append(handler)

    async def publish(
        self, event_type: str, data: dict[str, Any] | None = None, source: str = "kernel"
    ) -> Event:
        event = Event(type=event_type, data=data or {}, source=source)
        self.history.append(event)
        handlers = [*self._subscribers.get(event_type, []), *self._subscribers.get("*", [])]
        for handler in handlers:
            result = handler(event)
            if inspect.isawaitable(result):
                await result
        return event

    def recent(self, limit: int = 100) -> list[Event]:
        return self.history[-limit:]
