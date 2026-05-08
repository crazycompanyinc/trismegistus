"""Shared memory bus."""

from __future__ import annotations

import inspect
from collections import defaultdict
from typing import Any, Awaitable, Callable

MemoryHandler = Callable[[str, Any, str], Any | Awaitable[Any]]


class SharedMemory:
    def __init__(self) -> None:
        self._store: dict[str, dict[str, Any]] = defaultdict(dict)
        self._subscribers: dict[tuple[str, str], list[MemoryHandler]] = defaultdict(list)

    async def set(self, key: str, value: Any, scope: str = "global") -> None:
        self._store[scope][key] = value
        for handler in self._subscribers.get((scope, key), []) + self._subscribers.get((scope, "*"), []):
            result = handler(key, value, scope)
            if inspect.isawaitable(result):
                await result

    def get(self, key: str, scope: str = "global", default: Any = None) -> Any:
        return self._store.get(scope, {}).get(key, default)

    def scope(self, scope: str = "global") -> dict[str, Any]:
        return dict(self._store.get(scope, {}))

    def subscribe_to_changes(self, key: str, handler: MemoryHandler, scope: str = "global") -> None:
        self._subscribers[(scope, key)].append(handler)
