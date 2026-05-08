import pytest

from trismegistus.kernel import Kernel
from trismegistus.kernel.clock import Clock
from trismegistus.kernel.config import Config
from trismegistus.kernel.events import EventBus
from trismegistus.kernel.memory import SharedMemory
from trismegistus.kernel.process import AgentProcessManager, AgentStatus
from trismegistus.kernel.router import MessageRouter
from trismegistus.kernel.security import SecurityManager


@pytest.mark.asyncio
async def test_create_agent_emits_event():
    kernel = Kernel()
    agent = await kernel.create_agent({"name": "dev"})
    assert agent.name == "dev"
    assert kernel.events.history[-1].type == "agent.created"


@pytest.mark.asyncio
async def test_start_stop_agent_status():
    kernel = Kernel()
    agent = await kernel.create_agent({"name": "dev"})
    await kernel.start_agent(agent.id)
    assert kernel.get_agent_status(agent.id) == "running"
    await kernel.stop_agent(agent.id)
    assert kernel.get_agent_status(agent.id) == "stopped"


@pytest.mark.asyncio
async def test_checkpoint_restore_agent():
    kernel = Kernel()
    agent = await kernel.create_agent({"name": "dev", "version": 1})
    checkpoint = await kernel.checkpoint_agent(agent.id)
    agent.config["version"] = 2
    restored = await kernel.restore_agent(agent.id, checkpoint.id)
    assert restored.config["version"] == 1
    assert restored.status == AgentStatus.RESTORED


def test_process_manager_get_by_name():
    manager = AgentProcessManager()
    agent = manager.create_agent("cto")
    assert manager.get("cto").id == agent.id


def test_process_manager_missing_agent_raises():
    manager = AgentProcessManager()
    with pytest.raises(KeyError):
        manager.get("missing")


@pytest.mark.asyncio
async def test_event_bus_subscribe_and_publish():
    bus = EventBus()
    seen = []
    bus.subscribe("x", lambda event: seen.append(event.type))
    await bus.publish("x", {"ok": True})
    assert seen == ["x"]


@pytest.mark.asyncio
async def test_event_bus_wildcard():
    bus = EventBus()
    seen = []
    bus.subscribe("*", lambda event: seen.append(event.type))
    await bus.publish("a")
    await bus.publish("b")
    assert seen == ["a", "b"]


def test_message_router_send_and_priority_order():
    router = MessageRouter()
    router.send_message("a", "b", "low", {}, priority=0)
    router.send_message("a", "b", "high", {}, priority=10)
    assert [message.type for message in router.inbox("b")] == ["high", "low"]


def test_message_router_topic_publish():
    router = MessageRouter()
    router.subscribe_to_topic("a", "ops")
    router.subscribe_to_topic("b", "ops")
    messages = router.publish_topic("a", "ops", {"hello": "world"})
    assert len(messages) == 1
    assert router.inbox("b")[0].type == "topic.ops"


@pytest.mark.asyncio
async def test_kernel_send_message_records_events():
    kernel = Kernel()
    a = await kernel.create_agent({"name": "a"})
    b = await kernel.create_agent({"name": "b"})
    message = await kernel.send_message(a.id, b.id, {"hello": "world"})
    assert message.payload["hello"] == "world"
    assert kernel.router.inbox(b.id)
    assert "message.sent" in [event.type for event in kernel.events.history]


@pytest.mark.asyncio
async def test_kernel_send_message_denied_for_unknown_sender():
    kernel = Kernel()
    b = await kernel.create_agent({"name": "b"})
    with pytest.raises(PermissionError):
        await kernel.send_message("intruder", b.id, {})
    assert kernel.events.history[-1].type == "violation.detected"


@pytest.mark.asyncio
async def test_shared_memory_set_get_and_subscribe():
    memory = SharedMemory()
    seen = []
    memory.subscribe_to_changes("k", lambda key, value, scope: seen.append((key, value, scope)))
    await memory.set("k", "v")
    assert memory.get("k") == "v"
    assert seen == [("k", "v", "global")]


def test_security_grant_revoke_and_audit():
    security = SecurityManager()
    security.grant_permission("a", "read", "file")
    assert security.check_permission("a", "read", "file")
    security.revoke_permission("a", "read", "file")
    assert not security.check_permission("a", "read", "file")
    assert len(security.audit_entries) == 2


def test_clock_freeze_resume():
    clock = Clock()
    frozen = clock.freeze()
    assert clock.now() == frozen
    clock.resume()
    assert clock.now() != frozen


def test_config_nested_get():
    config = Config({"x": {"y": 3}})
    assert config.get("x.y") == 3
    assert config.get("x.z", "fallback") == "fallback"


def test_kernel_status_shape():
    kernel = Kernel()
    status = kernel.status()
    assert status["agents"] == []
    assert status["events"] == 0
