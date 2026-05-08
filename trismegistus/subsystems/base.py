"""Subsystem contract for HERMES integrations."""

from __future__ import annotations

from abc import ABC
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any

from trismegistus.kernel.events import Event


@dataclass(frozen=True)
class HealthStatus:
    name: str
    status: str
    details: dict[str, Any] = field(default_factory=dict)
    checked_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def asdict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "status": self.status,
            "details": self.details,
            "checked_at": self.checked_at.isoformat(),
        }


class Subsystem(ABC):
    name: str = "subsystem"
    version: str = "0.1.0"
    dependencies: list[str] = []
    capabilities: list[str] = []

    def __init__(self) -> None:
        self.kernel: Any | None = None
        self.initialized = False
        self.events_seen: list[str] = []

    async def initialize(self, kernel: Any) -> None:
        self.kernel = kernel
        self.initialized = True

    async def shutdown(self) -> None:
        self.initialized = False

    async def health(self) -> HealthStatus:
        return HealthStatus(
            name=self.name,
            status="healthy" if self.initialized else "stopped",
            details={"version": self.version, "events_seen": len(self.events_seen)},
        )

    def get_capabilities(self) -> list[str]:
        return list(self.capabilities)

    async def handle_event(self, event: Event) -> None:
        self.events_seen.append(event.type)


class BuiltinSubsystem(Subsystem):
    """Reusable adapter for the 21 project integrations."""

    async def handle_event(self, event: Event) -> None:
        await super().handle_event(event)
        if not self.kernel:
            return
        if self.name == "changelog" and event.type != "chronicle.recorded":
            await self.kernel.memory.set(f"event:{event.id}", event.type, scope="chronicle")
        if self.name == "ledger" and event.type == "agent.started":
            await self.kernel.memory.set("last_cost_event", event.data, scope="ledger")
        if self.name == "telepathy" and event.type.startswith("agent."):
            await self.kernel.memory.set("radar:last_agent_event", event.data, scope="telepathy")
        if self.name in {"sentry", "sentinel"} and event.type == "violation.detected":
            await self.kernel.memory.set("last_violation", event.data, scope=self.name)
