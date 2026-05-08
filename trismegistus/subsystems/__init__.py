"""Subsystem registry and discovery."""

from __future__ import annotations

from dataclasses import dataclass
from importlib import import_module

from trismegistus.subsystems.base import BuiltinSubsystem, HealthStatus, Subsystem


@dataclass(frozen=True)
class SubsystemSpec:
    name: str
    description: str
    capabilities: list[str]
    dependencies: list[str]


SUBSYSTEM_SPECS: list[SubsystemSpec] = [
    SubsystemSpec("resurrection", "Process manager for checkpoint, recovery, and time-travel.", ["checkpoint", "restore", "replay"], []),
    SubsystemSpec("protocol", "Network layer for message formats, routing, and discovery.", ["route", "discover", "broadcast"], []),
    SubsystemSpec("collective", "Shared context, knowledge graph, and consensus memory.", ["remember", "query", "consensus"], []),
    SubsystemSpec("fleet", "Deployment, scaling, packaging, and health checks.", ["deploy", "scale", "healthcheck"], []),
    SubsystemSpec("telepathy", "Real-time workspace monitoring and radar.", ["radar", "monitor", "presence"], []),
    SubsystemSpec("sentry", "Behavioral monitoring and violation detection.", ["detect", "alert", "enforce"], ["passport"]),
    SubsystemSpec("passport", "Identity, credentials, reputation, and delegation.", ["identity", "credentials", "delegate"], []),
    SubsystemSpec("constitution", "Governance engine for laws, rights, courts, and enforcement.", ["govern", "adjudicate", "rights"], ["passport"]),
    SubsystemSpec("quorum", "Voting, arbitration, dispute resolution, and appeals.", ["vote", "arbitrate", "appeal"], ["constitution"]),
    SubsystemSpec("contract", "Intent publishing, negotiation, and witnessing.", ["propose", "negotiate", "witness"], ["passport"]),
    SubsystemSpec("arena", "Scenario testing, chaos engineering, and simulation.", ["simulate", "chaos", "verify"], []),
    SubsystemSpec("oracle", "Incident prediction and prevention analytics.", ["predict", "forecast", "prevent"], []),
    SubsystemSpec("causalchain", "Root cause analysis and incident reconstruction.", ["analyze", "reconstruct", "explain"], []),
    SubsystemSpec("syncguard", "Invariant detection and drift prevention.", ["invariant", "drift", "consistency"], []),
    SubsystemSpec("diffguard", "Semantic PR review and intent verification.", ["review", "verify", "annotate"], []),
    SubsystemSpec("forge", "Autonomous code evolution and refactoring.", ["evolve", "refactor", "optimize"], ["arena", "diffguard"]),
    SubsystemSpec("changelog", "Audit trail ingestion and narrative generation.", ["record", "chronicle", "narrate"], []),
    SubsystemSpec("nexus", "Plugin system and universal tool integration.", ["plugin", "tool", "extension"], []),
    SubsystemSpec("bazaar", "Agent marketplace, hiring, escrow, and reputation.", ["hire", "escrow", "reputation"], ["ledger", "passport"]),
    SubsystemSpec("ledger", "Cost tracking, budgets, and forecasting.", ["budget", "cost", "forecast"], []),
    SubsystemSpec("sentinel", "Security operations center for threat response.", ["investigate", "contain", "respond"], ["sentry"]),
]


def get_specs() -> list[SubsystemSpec]:
    return list(SUBSYSTEM_SPECS)


def get_spec(name: str) -> SubsystemSpec:
    for spec in SUBSYSTEM_SPECS:
        if spec.name == name:
            return spec
    raise KeyError(name)


def create_subsystem(name: str) -> Subsystem:
    module = import_module(f"trismegistus.subsystems.{name}")
    return module.create()


def create_default_subsystems() -> list[Subsystem]:
    return [create_subsystem(spec.name) for spec in SUBSYSTEM_SPECS]


__all__ = [
    "BuiltinSubsystem",
    "HealthStatus",
    "Subsystem",
    "SubsystemSpec",
    "SUBSYSTEM_SPECS",
    "create_default_subsystems",
    "create_subsystem",
    "get_spec",
    "get_specs",
]
