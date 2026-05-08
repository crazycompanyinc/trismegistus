import pytest

from trismegistus.kernel import Kernel


@pytest.mark.asyncio
async def test_agent_birth_pipeline_initializes_identity_security_and_events():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    agent = await kernel.create_agent({"name": "new-agent", "role": "builder"})
    assert kernel.security.check_permission(agent.id, "message", "anyone")
    assert "agent.created" in [event.type for event in kernel.events.history]
    assert len(kernel.subsystems) == 21


@pytest.mark.asyncio
async def test_interaction_pipeline_routes_and_chronicles_message():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    a = await kernel.create_agent({"name": "cto"})
    b = await kernel.create_agent({"name": "developer"})
    await kernel.events.publish("contract.proposed", {"from": a.id, "to": b.id})
    await kernel.send_message(a.id, b.id, {"intent": "build"})
    assert kernel.router.inbox(b.id)[0].payload["intent"] == "build"
    assert kernel.memory.scope("chronicle")


@pytest.mark.asyncio
async def test_incident_response_pipeline_records_violation_and_restore():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    agent = await kernel.create_agent({"name": "worker"})
    checkpoint = await kernel.checkpoint_agent(agent.id)
    await kernel.events.publish("violation.detected", {"agent": agent.id})
    await kernel.events.publish("incident.detected", {"agent": agent.id})
    restored = await kernel.restore_agent(agent.id, checkpoint.id)
    assert restored.status.value == "restored"
    assert kernel.memory.get("last_violation", scope="sentinel")["agent"] == agent.id


@pytest.mark.asyncio
async def test_economic_loop_events_are_visible():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    await kernel.events.publish("bazaar.hired", {"agent": "dev"})
    await kernel.memory.set("platform", {"limit": 100}, scope="ledger")
    await kernel.events.publish("quorum.arbitrated", {"case": "payment"})
    assert kernel.memory.get("platform", scope="ledger")["limit"] == 100
    assert "quorum.arbitrated" in kernel.memory.scope("chronicle").values()


@pytest.mark.asyncio
async def test_evolution_loop_events_are_visible():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    for event_type in ["arena.simulated", "forge.proposed", "diffguard.reviewed", "fleet.deployed"]:
        await kernel.events.publish(event_type, {"ok": True})
    chronicle = kernel.memory.scope("chronicle")
    assert "forge.proposed" in chronicle.values()
    assert "fleet.deployed" in chronicle.values()


@pytest.mark.asyncio
async def test_demo_scenario_core_steps():
    kernel = Kernel()
    await kernel.initialize_subsystems()
    agents = [await kernel.create_agent({"name": name}) for name in ["CTO", "Developer", "Reviewer", "Security", "DevOps"]]
    for agent in agents:
        await kernel.start_agent(agent.id)
    checkpoint = await kernel.checkpoint_agent(agents[1].id)
    await kernel.events.publish("oracle.predicted", {"risk": "medium"})
    await kernel.events.publish("causalchain.analyzed", {"root": "configuration"})
    await kernel.restore_agent(agents[1].id, checkpoint.id)
    assert len(kernel.list_agents()) == 5
    assert kernel.get_agent_status(agents[1].id) == "restored"
