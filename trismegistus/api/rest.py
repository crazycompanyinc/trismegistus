"""FastAPI REST API for HERMES."""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Any

from fastapi import FastAPI, HTTPException, WebSocket
from pydantic import BaseModel, Field

from trismegistus.kernel import Kernel
from trismegistus.kernel.state import serialize_agent, serialize_checkpoint, serialize_event


class AgentCreate(BaseModel):
    name: str
    role: str | None = None
    capabilities: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class MessageCreate(BaseModel):
    from_agent: str
    to: str
    type: str = "message"
    payload: dict[str, Any] = Field(default_factory=dict)
    priority: int = 0


class RestoreRequest(BaseModel):
    checkpoint_id: str


def create_app(kernel: Kernel | None = None) -> FastAPI:
    @asynccontextmanager
    async def lifespan(app: FastAPI):
        if not app.state.kernel.subsystems:
            await app.state.kernel.initialize_subsystems()
        yield

    app = FastAPI(title="HERMES Agent OS", version="0.1.0", lifespan=lifespan)
    app.state.kernel = kernel or Kernel()

    @app.get("/agents")
    async def list_agents() -> list[dict[str, Any]]:
        return [serialize_agent(agent) for agent in app.state.kernel.list_agents()]

    @app.post("/agents")
    async def create_agent(payload: AgentCreate) -> dict[str, Any]:
        data = payload.model_dump() if hasattr(payload, "model_dump") else payload.dict()
        agent = await app.state.kernel.create_agent(data)
        return serialize_agent(agent)

    @app.get("/agents/{agent_id}")
    async def get_agent(agent_id: str) -> dict[str, Any]:
        try:
            return serialize_agent(app.state.kernel.processes.get(agent_id))
        except KeyError as exc:
            raise HTTPException(status_code=404, detail=str(exc)) from exc

    @app.post("/agents/{agent_id}/start")
    async def start_agent(agent_id: str) -> dict[str, Any]:
        return serialize_agent(await app.state.kernel.start_agent(agent_id))

    @app.post("/agents/{agent_id}/stop")
    async def stop_agent(agent_id: str) -> dict[str, Any]:
        return serialize_agent(await app.state.kernel.stop_agent(agent_id))

    @app.post("/agents/{agent_id}/checkpoint")
    async def checkpoint_agent(agent_id: str) -> dict[str, Any]:
        return serialize_checkpoint(await app.state.kernel.checkpoint_agent(agent_id))

    @app.post("/agents/{agent_id}/restore")
    async def restore_agent(agent_id: str, payload: RestoreRequest) -> dict[str, Any]:
        return serialize_agent(await app.state.kernel.restore_agent(agent_id, payload.checkpoint_id))

    @app.get("/agents/{agent_id}/logs")
    async def agent_logs(agent_id: str) -> list[str]:
        return list(app.state.kernel.processes.get(agent_id).logs)

    @app.get("/agents/{agent_id}/status")
    async def agent_status(agent_id: str) -> dict[str, str]:
        return {"status": app.state.kernel.get_agent_status(agent_id)}

    @app.get("/system/status")
    async def system_status() -> dict[str, Any]:
        return app.state.kernel.status()

    @app.get("/system/health")
    async def system_health() -> dict[str, Any]:
        return await app.state.kernel.health()

    @app.get("/system/radar")
    async def system_radar() -> dict[str, Any]:
        return {
            "agents": [serialize_agent(agent) for agent in app.state.kernel.list_agents()],
            "latest_agent_event": app.state.kernel.memory.get("radar:last_agent_event", scope="telepathy"),
            "events": [serialize_event(event) for event in app.state.kernel.events.recent(25)],
        }

    @app.post("/messages")
    async def send_message(payload: MessageCreate) -> dict[str, Any]:
        msg = await app.state.kernel.send_message(
            payload.from_agent, payload.to, payload.payload, payload.type, payload.priority
        )
        return msg.asdict()

    @app.get("/messages/{agent_id}")
    async def get_messages(agent_id: str) -> list[dict[str, Any]]:
        return [message.asdict() for message in app.state.kernel.router.inbox(agent_id)]

    @app.get("/security/events")
    async def security_events() -> list[dict[str, Any]]:
        return [serialize_event(event) for event in app.state.kernel.events.recent(100) if event.type.startswith("violation")]

    @app.get("/security/violations")
    async def security_violations() -> dict[str, Any]:
        return {"last": app.state.kernel.memory.get("last_violation", scope="sentry")}

    @app.post("/security/respond")
    async def security_respond(payload: dict[str, Any]) -> dict[str, Any]:
        event = await app.state.kernel.events.publish("incident.responded", payload, source="sentinel")
        return serialize_event(event)

    @app.get("/budgets")
    async def budgets() -> dict[str, Any]:
        return app.state.kernel.memory.scope("ledger")

    @app.post("/budgets")
    async def set_budget(payload: dict[str, Any]) -> dict[str, Any]:
        await app.state.kernel.memory.set(payload["name"], payload, scope="ledger")
        await app.state.kernel.events.publish("budget.updated", payload, source="ledger")
        return payload

    @app.get("/budgets/alerts")
    async def budget_alerts() -> list[dict[str, Any]]:
        return [event.data for event in app.state.kernel.events.recent(100) if event.type == "budget.exceeded"]

    @app.get("/budgets/forecast")
    async def budget_forecast() -> dict[str, Any]:
        budgets = app.state.kernel.memory.scope("ledger")
        return {"items": budgets, "forecast": "stable" if budgets else "unknown"}

    @app.get("/chronicle")
    async def chronicle() -> dict[str, Any]:
        return app.state.kernel.memory.scope("chronicle")

    @app.get("/chronicle/narrative")
    async def chronicle_narrative() -> dict[str, str]:
        events = [event.type for event in app.state.kernel.events.recent(20)]
        return {"narrative": " -> ".join(events)}

    @app.websocket("/ws/events")
    async def websocket_events(websocket: WebSocket) -> None:
        await websocket.accept()
        for event in app.state.kernel.events.recent(25):
            await websocket.send_json(serialize_event(event))
        await websocket.close()

    @app.websocket("/ws/radar")
    async def websocket_radar(websocket: WebSocket) -> None:
        await websocket.accept()
        await websocket.send_json({"status": app.state.kernel.status()})
        await websocket.close()

    return app
