"""Local multi-agent assistant package.

Isolated from the audited main application schema: agent state lives in
``backend/.runtime/agent_system.db``. The package is additive and read-only by
default, with approval-gated self-service writes.
"""

__all__ = ["api", "orchestrator", "tools", "agents", "knowledge"]
