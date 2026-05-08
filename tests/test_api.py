import pytest
from httpx import ASGITransport, AsyncClient

from trismegistus.api.rest import create_app
from trismegistus.kernel import Kernel


def make_client():
    app = create_app(Kernel())
    return AsyncClient(transport=ASGITransport(app=app), base_url="http://testserver")


@pytest.mark.asyncio
async def test_agents_crud_flow():
    async with make_client() as client:
        created = (await client.post("/agents", json={"name": "api-dev"})).json()
        assert created["name"] == "api-dev"
        assert (await client.post(f"/agents/{created['id']}/start")).json()["status"] == "running"
        checkpoint = (await client.post(f"/agents/{created['id']}/checkpoint")).json()
        assert checkpoint["agent_id"] == created["id"]
        assert (await client.post(f"/agents/{created['id']}/stop")).json()["status"] == "stopped"
        restored = (await client.post(f"/agents/{created['id']}/restore", json={"checkpoint_id": checkpoint["id"]})).json()
        assert restored["status"] == "restored"


@pytest.mark.asyncio
async def test_agent_logs_and_status_routes():
    async with make_client() as client:
        created = (await client.post("/agents", json={"name": "logs"})).json()
        assert (await client.get(f"/agents/{created['id']}/status")).json()["status"] == "created"
        logs = (await client.get(f"/agents/{created['id']}/logs")).json()
        assert "created" in "\n".join(logs)


@pytest.mark.asyncio
async def test_system_routes():
    async with make_client() as client:
        assert "agents" in (await client.get("/system/status")).json()
        assert isinstance((await client.get("/system/health")).json(), dict)
        assert "events" in (await client.get("/system/radar")).json()


@pytest.mark.asyncio
async def test_message_routes():
    async with make_client() as client:
        a = (await client.post("/agents", json={"name": "a"})).json()
        b = (await client.post("/agents", json={"name": "b"})).json()
        sent = (await client.post("/messages", json={"from_agent": a["id"], "to": b["id"], "payload": {"x": 1}})).json()
        assert sent["payload"] == {"x": 1}
        assert (await client.get(f"/messages/{b['id']}")).json()[0]["id"] == sent["id"]


@pytest.mark.asyncio
async def test_security_routes():
    async with make_client() as client:
        assert (await client.get("/security/events")).json() == []
        assert "last" in (await client.get("/security/violations")).json()
        assert (await client.post("/security/respond", json={"action": "contain"})).json()["type"] == "incident.responded"


@pytest.mark.asyncio
async def test_budget_routes():
    async with make_client() as client:
        budget = (await client.post("/budgets", json={"name": "platform", "limit": 100})).json()
        assert budget["limit"] == 100
        assert "platform" in (await client.get("/budgets")).json()
        assert "forecast" in (await client.get("/budgets/forecast")).json()
        assert (await client.get("/budgets/alerts")).json() == []


@pytest.mark.asyncio
async def test_chronicle_routes():
    async with make_client() as client:
        assert isinstance((await client.get("/chronicle")).json(), dict)
        assert "narrative" in (await client.get("/chronicle/narrative")).json()


def test_websocket_routes_are_registered():
    paths = {route.path for route in create_app(Kernel()).routes}
    assert "/ws/events" in paths
    assert "/ws/radar" in paths


@pytest.mark.asyncio
async def test_missing_agent_returns_404():
    async with make_client() as client:
        assert (await client.get("/agents/missing")).status_code == 404
