"""Capability and permission system."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone


@dataclass(frozen=True)
class AuditEntry:
    agent: str
    action: str
    resource: str
    result: bool
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class SecurityManager:
    def __init__(self) -> None:
        self.permissions: set[tuple[str, str, str]] = set()
        self.audit_entries: list[AuditEntry] = []

    def grant_permission(self, agent: str, action: str, resource: str) -> None:
        self.permissions.add((agent, action, resource))

    def revoke_permission(self, agent: str, action: str, resource: str) -> None:
        self.permissions.discard((agent, action, resource))

    def check_permission(self, agent: str, action: str, resource: str) -> bool:
        allowed = (
            (agent, action, resource) in self.permissions
            or (agent, action, "*") in self.permissions
            or (agent, "*", resource) in self.permissions
            or (agent, "*", "*") in self.permissions
        )
        self.audit_log(agent, action, resource, allowed)
        return allowed

    def audit_log(self, agent: str, action: str, resource: str, result: bool) -> AuditEntry:
        entry = AuditEntry(agent=agent, action=action, resource=resource, result=result)
        self.audit_entries.append(entry)
        return entry
