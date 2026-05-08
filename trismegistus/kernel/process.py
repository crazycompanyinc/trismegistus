"""Agent lifecycle management."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
from typing import Any
from uuid import uuid4


class AgentStatus(str, Enum):
    CREATED = "created"
    RUNNING = "running"
    STOPPED = "stopped"
    CRASHED = "crashed"
    RESTORED = "restored"


@dataclass
class Agent:
    id: str
    name: str
    config: dict[str, Any]
    status: AgentStatus = AgentStatus.CREATED
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))
    logs: list[str] = field(default_factory=list)
    checkpoint_ids: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Checkpoint:
    id: str
    agent_id: str
    state: dict[str, Any]
    created_at: datetime = field(default_factory=lambda: datetime.now(timezone.utc))


class AgentProcessManager:
    def __init__(self) -> None:
        self.agents: dict[str, Agent] = {}
        self.checkpoints: dict[str, Checkpoint] = {}

    def create_agent(self, name: str, config: dict[str, Any] | None = None) -> Agent:
        agent_id = str(uuid4())
        agent = Agent(id=agent_id, name=name, config=config or {})
        agent.logs.append(f"agent {name} created")
        self.agents[agent_id] = agent
        return agent

    def get(self, agent_id_or_name: str) -> Agent:
        if agent_id_or_name in self.agents:
            return self.agents[agent_id_or_name]
        for agent in self.agents.values():
            if agent.name == agent_id_or_name:
                return agent
        raise KeyError(f"agent not found: {agent_id_or_name}")

    def list_agents(self) -> list[Agent]:
        return sorted(self.agents.values(), key=lambda agent: agent.created_at)

    def start_agent(self, agent_id_or_name: str) -> Agent:
        agent = self.get(agent_id_or_name)
        agent.status = AgentStatus.RUNNING
        agent.updated_at = datetime.now(timezone.utc)
        agent.logs.append("started")
        return agent

    def stop_agent(self, agent_id_or_name: str) -> Agent:
        agent = self.get(agent_id_or_name)
        agent.status = AgentStatus.STOPPED
        agent.updated_at = datetime.now(timezone.utc)
        agent.logs.append("stopped")
        return agent

    def checkpoint_agent(self, agent_id_or_name: str) -> Checkpoint:
        agent = self.get(agent_id_or_name)
        checkpoint = Checkpoint(
            id=str(uuid4()),
            agent_id=agent.id,
            state={
                "name": agent.name,
                "config": dict(agent.config),
                "status": agent.status.value,
                "logs": list(agent.logs),
            },
        )
        self.checkpoints[checkpoint.id] = checkpoint
        agent.checkpoint_ids.append(checkpoint.id)
        agent.logs.append(f"checkpoint {checkpoint.id}")
        return checkpoint

    def restore_agent(self, agent_id_or_name: str, checkpoint_id: str) -> Agent:
        agent = self.get(agent_id_or_name)
        checkpoint = self.checkpoints[checkpoint_id]
        if checkpoint.agent_id != agent.id:
            raise ValueError("checkpoint belongs to a different agent")
        agent.config = dict(checkpoint.state["config"])
        agent.status = AgentStatus.RESTORED
        agent.updated_at = datetime.now(timezone.utc)
        agent.logs = [*checkpoint.state.get("logs", []), f"restored {checkpoint.id}"]
        return agent
