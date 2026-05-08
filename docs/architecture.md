# HERMES Architecture

HERMES is organized as a kernel plus pluggable subsystems. The kernel owns
agent lifecycle, events, routing, shared memory, security, temporal control,
configuration, and global status. Subsystems subscribe to kernel events and
expose health and capability metadata.

The 21 built-in subsystems are loaded through `hermes.subsystems`. Each
subsystem implements `initialize`, `shutdown`, `health`, `get_capabilities`,
and `handle_event`.

All cross-system coordination goes through events. Kernel operations emit
events such as `agent.created`, `agent.started`, `message.sent`,
`violation.detected`, and subsystem lifecycle events.
