import pytest

from trismegistus.kernel import Kernel
from trismegistus.subsystems import SUBSYSTEM_SPECS, create_default_subsystems, create_subsystem, get_spec


@pytest.mark.parametrize("spec", SUBSYSTEM_SPECS)
def test_each_subsystem_can_be_created(spec):
    subsystem = create_subsystem(spec.name)
    assert subsystem.name == spec.name
    assert subsystem.get_capabilities() == spec.capabilities


@pytest.mark.parametrize("spec", SUBSYSTEM_SPECS)
def test_each_subsystem_spec_is_discoverable(spec):
    assert get_spec(spec.name).description
    assert isinstance(get_spec(spec.name).dependencies, list)


def test_default_subsystems_count():
    assert len(create_default_subsystems()) == 21


@pytest.mark.asyncio
async def test_initialize_all_subsystems():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    assert len(kernel.subsystems) == 21
    assert all(subsystem.initialized for subsystem in kernel.subsystems.values())


@pytest.mark.asyncio
async def test_health_all_subsystems():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    health = await kernel.health()
    assert len(health) == 21
    assert {item["status"] for item in health.values()} == {"healthy"}


@pytest.mark.asyncio
async def test_changelog_records_events_to_memory():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    await kernel.events.publish("custom.event", {"x": 1})
    assert "custom.event" in kernel.memory.scope("chronicle").values()


@pytest.mark.asyncio
async def test_telepathy_records_agent_events():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    await kernel.create_agent({"name": "radar"})
    assert kernel.memory.get("radar:last_agent_event", scope="telepathy") is not None


@pytest.mark.asyncio
async def test_ledger_records_start_event():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    agent = await kernel.create_agent({"name": "billable"})
    await kernel.start_agent(agent.id)
    assert kernel.memory.get("last_cost_event", scope="ledger") is not None


@pytest.mark.asyncio
async def test_sentry_and_sentinel_record_violations():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    await kernel.events.publish("violation.detected", {"agent": "x"})
    assert kernel.memory.get("last_violation", scope="sentry") == {"agent": "x"}
    assert kernel.memory.get("last_violation", scope="sentinel") == {"agent": "x"}


@pytest.mark.asyncio
async def test_shutdown_all_subsystems():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    await kernel.shutdown_subsystems()
    assert all(not subsystem.initialized for subsystem in kernel.subsystems.values())
