"""Global kernel object tying together HERMES primitives."""

from __future__ import annotations

from typing import Any

from trismegistus.kernel.clock import Clock
from trismegistus.kernel.config import Config
from trismegistus.kernel.events import Event, EventBus
from trismegistus.kernel.memory import SharedMemory
from trismegistus.kernel.process import Agent, AgentProcessManager, Checkpoint
from trismegistus.kernel.router import Message, MessageRouter
from trismegistus.kernel.security import SecurityManager


class Kernel:
    def __init__(self, config: Config | dict[str, Any] | None = None) -> None:
        self.config = config if isinstance(config, Config) else Config(config)
        self.events = EventBus()
        self.processes = AgentProcessManager()
        self.router = MessageRouter()
        self.memory = SharedMemory()
        self.security = SecurityManager()
        self.clock = Clock()
        self.subsystems: dict[str, Any] = {}

    async def create_agent(self, config: dict[str, Any]) -> Agent:
        name = config.get("name")
        if not name:
            raise ValueError("agent config requires a name")
        agent = self.processes.create_agent(name=name, config=config)
        self.router.inboxes.setdefault(agent.id, [])
        self.security.grant_permission(agent.id, "message", "*")
        await self.events.publish("agent.created", {"agent": serialize_agent(agent)})
        return agent

    async def start_agent(self, agent_id: str) -> Agent:
        agent = self.processes.start_agent(agent_id)
        await self.events.publish("agent.started", {"agent": serialize_agent(agent)})
        return agent

    async def stop_agent(self, agent_id: str) -> Agent:
        agent = self.processes.stop_agent(agent_id)
        await self.events.publish("agent.stopped", {"agent": serialize_agent(agent)})
        return agent

    async def checkpoint_agent(self, agent_id: str) -> Checkpoint:
        checkpoint = self.processes.checkpoint_agent(agent_id)
        await self.events.publish("agent.checkpointed", {"checkpoint": serialize_checkpoint(checkpoint)})
        return checkpoint

    async def restore_agent(self, agent_id: str, checkpoint_id: str) -> Agent:
        agent = self.processes.restore_agent(agent_id, checkpoint_id)
        await self.events.publish("agent.restored", {"agent": serialize_agent(agent), "checkpoint_id": checkpoint_id})
        return agent

    def get_agent_status(self, agent_id: str) -> str:
        return self.processes.get(agent_id).status.value

    def list_agents(self) -> list[Agent]:
        return self.processes.list_agents()

    async def send_message(
        self, from_agent: str, to: str, message: dict[str, Any], message_type: str = "message", priority: int = 0
    ) -> Message:
        if not self.security.check_permission(from_agent, "message", to):
            await self.events.publish("violation.detected", {"agent": from_agent, "action": "message", "resource": to})
            raise PermissionError(f"{from_agent} cannot message {to}")
        routed = self.router.send_message(from_agent, to, message_type, message, priority)
        await self.events.publish("message.sent", {"message": routed.asdict()})
        await self.events.publish("message.received", {"message": routed.asdict()})
        return routed

    async def initialize_subsystems(self) -> None:
        from trismegistus.subsystems import create_default_subsystems

        for subsystem in create_default_subsystems():
            self.subsystems[subsystem.name] = subsystem
            self.events.subscribe("*", subsystem.handle_event)
        for subsystem in self.subsystems.values():
            await subsystem.initialize(self)
            await self.events.publish("subsystem.initialized", {"name": subsystem.name}, source=subsystem.name)

    async def shutdown_subsystems(self) -> None:
        for subsystem in reversed(list(self.subsystems.values())):
            await subsystem.shutdown()
            await self.events.publish("subsystem.shutdown", {"name": subsystem.name}, source=subsystem.name)

    async def health(self) -> dict[str, Any]:
        return {name: (await subsystem.health()).asdict() for name, subsystem in self.subsystems.items()}

    def status(self) -> dict[str, Any]:
        return {
            "agents": [serialize_agent(agent) for agent in self.list_agents()],
            "subsystems": sorted(self.subsystems),
            "events": len(self.events.history),
            "audit_entries": len(self.security.audit_entries),
        }


def serialize_agent(agent: Agent) -> dict[str, Any]:
    return {
        "id": agent.id,
        "name": agent.name,
        "config": agent.config,
        "status": agent.status.value,
        "created_at": agent.created_at.isoformat(),
        "updated_at": agent.updated_at.isoformat(),
        "checkpoint_ids": list(agent.checkpoint_ids),
    }


def serialize_checkpoint(checkpoint: Checkpoint) -> dict[str, Any]:
    return {
        "id": checkpoint.id,
        "agent_id": checkpoint.agent_id,
        "state": checkpoint.state,
        "created_at": checkpoint.created_at.isoformat(),
    }


def serialize_event(event: Event) -> dict[str, Any]:
    return {
        "id": event.id,
        "type": event.type,
        "data": event.data,
        "timestamp": event.timestamp.isoformat(),
        "source": event.source,
    }
