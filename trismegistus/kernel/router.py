"""Inter-agent message router."""

from __future__ import annotations

from collections import defaultdict
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any
from uuid import uuid4


@dataclass(frozen=True)
class Message:
    from_agent: str
    to: str
    type: str
    payload: dict[str, Any]
    priority: int = 0
    id: str = field(default_factory=lambda: str(uuid4()))
    timestamp: datetime = field(default_factory=lambda: datetime.now(timezone.utc))

    def asdict(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "from": self.from_agent,
            "to": self.to,
            "type": self.type,
            "payload": self.payload,
            "timestamp": self.timestamp.isoformat(),
            "priority": self.priority,
        }


class MessageRouter:
    def __init__(self) -> None:
        self.inboxes: dict[str, list[Message]] = defaultdict(list)
        self.topics: dict[str, set[str]] = defaultdict(set)

    def send_message(
        self, from_agent: str, to: str, message_type: str, payload: dict[str, Any], priority: int = 0
    ) -> Message:
        message = Message(from_agent=from_agent, to=to, type=message_type, payload=payload, priority=priority)
        self.inboxes[to].append(message)
        return message

    def broadcast(self, from_agent: str, payload: dict[str, Any], message_type: str = "broadcast") -> list[Message]:
        recipients = sorted(set(self.inboxes) | {agent for agents in self.topics.values() for agent in agents})
        return [self.send_message(from_agent, recipient, message_type, payload) for recipient in recipients if recipient != from_agent]

    def subscribe_to_topic(self, agent: str, topic: str) -> None:
        self.topics[topic].add(agent)
        self.inboxes.setdefault(agent, [])

    def publish_topic(self, from_agent: str, topic: str, payload: dict[str, Any]) -> list[Message]:
        return [
            self.send_message(from_agent, agent, f"topic.{topic}", payload)
            for agent in sorted(self.topics.get(topic, set()))
            if agent != from_agent
        ]

    def inbox(self, agent: str) -> list[Message]:
        return sorted(self.inboxes.get(agent, []), key=lambda msg: (-msg.priority, msg.timestamp))
