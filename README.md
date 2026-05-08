# TRISMEGISTUS Agent Infrastructure Platform

## Overview
This repository represents a complete infrastructure platform for AI agents, built over multiple research and development sessions. It consists of 22 projects: 21 specialized agent infrastructure tools unified under TRISMEGISTUS — The Agent Operating System.

## Architecture

```
TRISMEGISTUS (Agent Operating System)
├── kernel/          — Core runtime (process mgmt, events, routing, memory, security)
├── subsystems/      — 21 pluggable subsystems
│   ├── resurrection/  — Agent persistence & checkpointing (44 tests)
│   ├── arena/         — Multi-agent testing & simulation (32 tests)
│   ├── fleet/         — Agent deployment & orchestration (40 tests)
│   ├── protocol/      — Standard agent communication (36 tests)
│   ├── collective/    — Shared memory & knowledge layer (39 tests)
│   ├── oracle/        — Incident prediction & prevention (39 tests)
│   ├── constitution/  — Agent governance framework (36 tests)
│   ├── nexus/         — Universal plugin system (41 tests)
│   ├── sentinel/      — Security operations center (39 tests)
│   ├── sentry/        — Agent behavioral monitoring (12 tests)
│   ├── passport/      — Agent identity & reputation (5 tests)
│   ├── telepathy/     — Real-time workspace awareness (37 tests)
│   ├── quorum/        — Decentralized agent arbitration (34 tests)
│   ├── contract/      — Inter-agent communication protocol (40 tests)
│   ├── causalchain/   — Causal incident analysis (30 tests)
│   ├── syncguard/     — Invariant drift detection (34 tests)
│   ├── diffguard/     — Semantic PR review (23 tests)
│   ├── forge/         — Autonomous code evolution (17 tests)
│   ├── changelog/     — Living project chronicle (29 tests)
│   ├── bazaar/        — Agent marketplace (4 tests)
│   ├── ledger/        — Agent financial system (3 tests)
│   └── (each is also a standalone project)
├── api/              — REST + GraphQL + WebSocket
├── cli/              — Unified `trismegistus` command
├── dashboard/        — Web UI
└── tests/            — 85 integration tests
```

## Standalone Projects (21)

| Project | Description | Tests | Repo |
|---------|-------------|-------|------|
| AgentContract v2 | Inter-agent communication protocol | 40 | github.com/crazycompanyinc/agentcontract |
| ChangelogAgent v2 | Project narrative engine | 29 | github.com/crazycompanyinc/changelogagent |
| Quorum v2 | Decentralized agent arbitration | 34 | github.com/crazycompanyinc/quorum |
| SentryAgent v2 | Agent behavioral monitoring | 12 | github.com/crazycompanyinc/sentryagent |
| Telepathy v2 | Real-time workspace awareness | 37 | github.com/crazycompanyinc/telepathy |
| DiffGuard v2 | Semantic PR review | 23 | github.com/crazycompanyinc/diffguard |
| CausalChain v2 | Causal incident analysis | 30 | github.com/crazycompanyinc/causalchain |
| SyncGuard v2 | Invariant drift detection | 34 | github.com/crazycompanyinc/syncguard |
| Oracle | Incident prediction & prevention | 39 | github.com/crazycompanyinc/oracle |
| Constitution | Agent governance framework | 36 | github.com/crazycompanyinc/constitution |
| Nexus | Universal plugin system | 41 | github.com/crazycompanyinc/nexus |
| Forge | Autonomous code evolution | 17 | github.com/crazycompanyinc/forge |
| Sentinel | Security operations center | 39 | github.com/crazycompanyinc/sentinel |
| Resurrection | Agent persistence & checkpointing | 44 | github.com/crazycompanyinc/resurrection |
| Arena | Multi-agent testing & simulation | 32 | github.com/crazycompanyinc/arena |
| Fleet | Agent deployment & orchestration | 40 | github.com/crazycompanyinc/fleet |
| Protocol | Standard agent communication | 36 | github.com/crazycompanyinc/protocol |
| Collective | Shared memory & knowledge layer | 39 | github.com/crazycompanyinc/collective |
| Bazaar | Agent marketplace | 4 | github.com/crazycompanyinc/bazaar |
| Ledger | Agent financial system | 3 | github.com/crazycompanyinc/ledger |
| Passport | Agent identity & reputation | 5 | github.com/crazycompanyinc/passport |

**Total: ~550+ tests across 22 repositories**

## The Big Idea

TRISMEGISTUS addresses the fundamental gap in AI agent infrastructure: **there is no operating system for agents**.

Today, building a multi-agent system requires duct-taping together dozens of tools. TRISMEGISTUS provides:
- **Agent lifecycle management** (create, start, stop, checkpoint, restore)
- **Standard communication** (message routing, pub/sub, broadcast)
- **Shared memory** (knowledge graph, context sharing, consensus)
- **Security** (identity, credentials, behavioral monitoring, governance)
- **Finance** (cost tracking, budgets, marketplace, payments)
- **Evolution** (code improvement, refactoring, testing)
- **Observability** (real-time radar, incident analysis, narratives)

This is what Linux was for processes. This is what Kubernetes was for containers. TRISMEGISTUS is for agents.

## Research Basis

Each project was built based on extensive research of:
- GitHub trending repositories (100+ agent projects analyzed)
- Hacker News discussions (500+ comments on agent coordination)
- LangChain, CrewAI, AutoGen issue trackers (100+ issues analyzed)
- Academic papers on multi-agent systems
- First principles analysis of what an agent OS needs

The 8 new projects (Resurrection, Arena, Fleet, Protocol, Collective, Bazaar, Ledger, Passport) specifically address the gaps identified in the research that no existing tool fills.

## Quick Start

```bash
# Install TRISMEGISTUS
pip install -e "."

# Initialize
trismegistus init

# Create agents
trismegistus agent create Felix-CTO --capabilities architecture,review
trismegistus agent create Agent-Alpha --capabilities python,security

# Start working
trismegistus agent start Felix-CTO
trismegistus agent start Agent-Alpha

# Monitor
trismegistus status
trismegistus radar

# Run simulation
trismegistus simulate incident-response

# View system health
trismegistus security
trismegistus budget
```

## License

MIT — Use freely, build amazing things.
