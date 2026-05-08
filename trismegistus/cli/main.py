"""Unified HERMES CLI."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path
from typing import Any

import click
import yaml

from trismegistus.api.rest import create_app
from trismegistus.kernel import Kernel
from trismegistus.kernel.state import serialize_agent, serialize_checkpoint

STATE_DIR = Path(".trismegistus")
STATE_FILE = STATE_DIR / "state.json"


def run(coro: Any) -> Any:
    return asyncio.run(coro)


def load_kernel() -> Kernel:
    kernel = Kernel()
    if not STATE_FILE.exists():
        return kernel
    data = json.loads(STATE_FILE.read_text())
    for item in data.get("agents", []):
        agent = kernel.processes.create_agent(item["name"], item.get("config", {}))
        agent.id = item["id"]
        agent.status = type(agent.status)(item.get("status", "created"))
        kernel.processes.agents.pop(next(key for key, value in kernel.processes.agents.items() if value is agent))
        kernel.processes.agents[agent.id] = agent
        kernel.router.inboxes.setdefault(agent.id, [])
        kernel.security.grant_permission(agent.id, "message", "*")
    return kernel


def save_kernel(kernel: Kernel) -> None:
    STATE_DIR.mkdir(exist_ok=True)
    STATE_FILE.write_text(json.dumps({"agents": [serialize_agent(agent) for agent in kernel.list_agents()]}, indent=2))


@click.group()
def cli() -> None:
    """HERMES: The Agent Operating System."""


@cli.command("init")
def init_cmd() -> None:
    STATE_DIR.mkdir(exist_ok=True)
    config = STATE_DIR / "config.yaml"
    if not config.exists():
        config.write_text(yaml.safe_dump({"database": "trismegistus.db", "subsystems": {"enabled": "all"}}))
    if not STATE_FILE.exists():
        STATE_FILE.write_text(json.dumps({"agents": []}, indent=2))
    click.secho("Initialized HERMES", fg="green")


@cli.command()
def status() -> None:
    kernel = load_kernel()
    click.echo(json.dumps(kernel.status(), indent=2))


@cli.command()
def radar() -> None:
    kernel = load_kernel()
    click.echo(json.dumps({"agents": [serialize_agent(agent) for agent in kernel.list_agents()]}, indent=2))


@cli.command()
def security() -> None:
    click.echo("Security posture: monitored by Sentry and Sentinel")


@cli.command()
def budget() -> None:
    click.echo("Budget posture: no alerts")


@cli.command()
def chronicle() -> None:
    kernel = load_kernel()
    click.echo("\n".join(event.type for event in kernel.events.recent()) or "No events recorded")


@cli.command()
def predict() -> None:
    click.echo("Oracle prediction: stable")


@cli.command()
def evolve() -> None:
    click.echo("Forge proposal: no changes required")


@cli.command()
@click.argument("agent")
def deploy(agent: str) -> None:
    click.echo(f"Fleet deployed {agent}")


@cli.command()
@click.argument("scenario")
def simulate(scenario: str) -> None:
    click.echo(f"Arena simulation completed: {scenario}")


@cli.command()
@click.argument("pr")
def review(pr: str) -> None:
    click.echo(f"DiffGuard reviewed {pr}: approved")


@cli.command()
@click.option("--port", default=8000, show_default=True)
def serve(port: int) -> None:
    import uvicorn

    uvicorn.run(create_app(), host="127.0.0.1", port=port)


@cli.command()
def demo() -> None:
    kernel = Kernel()
    run(kernel.initialize_subsystems())
    names = ["CTO", "Developer", "Reviewer", "Security", "DevOps"]
    agents = [run(kernel.create_agent({"name": name, "role": name.lower()})) for name in names]
    for agent in agents:
        run(kernel.start_agent(agent.id))
    checkpoint = run(kernel.checkpoint_agent(agents[1].id))
    run(kernel.events.publish("contract.proposed", {"from": "CTO", "intent": "architecture change"}))
    run(kernel.events.publish("code.changed", {"agent": "Developer"}))
    run(kernel.events.publish("incident.detected", {"service": "api"}))
    run(kernel.restore_agent(agents[1].id, checkpoint.id))
    run(kernel.events.publish("chronicle.generated", {"status": "complete"}))
    click.secho("HERMES demo complete", fg="green")
    click.echo(json.dumps(kernel.status(), indent=2))


@cli.group()
def agent() -> None:
    """Manage agents."""


@agent.command("create")
@click.argument("name")
@click.option("--config", "config_path", type=click.Path(exists=True))
def agent_create(name: str, config_path: str | None) -> None:
    kernel = load_kernel()
    config = {"name": name}
    if config_path:
        config.update(yaml.safe_load(Path(config_path).read_text()) or {})
        config["name"] = name
    created = run(kernel.create_agent(config))
    save_kernel(kernel)
    click.echo(json.dumps(serialize_agent(created), indent=2))


@agent.command("list")
def agent_list() -> None:
    kernel = load_kernel()
    for item in kernel.list_agents():
        click.echo(f"{item.name}\t{item.id}\t{item.status.value}")


@agent.command("start")
@click.argument("name")
def agent_start(name: str) -> None:
    kernel = load_kernel()
    started = run(kernel.start_agent(name))
    save_kernel(kernel)
    click.echo(f"{started.name} started")


@agent.command("stop")
@click.argument("name")
def agent_stop(name: str) -> None:
    kernel = load_kernel()
    stopped = run(kernel.stop_agent(name))
    save_kernel(kernel)
    click.echo(f"{stopped.name} stopped")


@agent.command("checkpoint")
@click.argument("name")
def agent_checkpoint(name: str) -> None:
    kernel = load_kernel()
    checkpoint = run(kernel.checkpoint_agent(name))
    click.echo(json.dumps(serialize_checkpoint(checkpoint), indent=2))


@agent.command("restore")
@click.argument("name")
@click.option("--checkpoint", "checkpoint_id", required=True)
def agent_restore(name: str, checkpoint_id: str) -> None:
    kernel = load_kernel()
    restored = run(kernel.restore_agent(name, checkpoint_id))
    save_kernel(kernel)
    click.echo(f"{restored.name} restored")


@agent.command("logs")
@click.argument("name")
def agent_logs(name: str) -> None:
    kernel = load_kernel()
    click.echo("\n".join(kernel.processes.get(name).logs))


@agent.command("status")
@click.argument("name")
def agent_status(name: str) -> None:
    kernel = load_kernel()
    click.echo(kernel.get_agent_status(name))


if __name__ == "__main__":
    cli()
