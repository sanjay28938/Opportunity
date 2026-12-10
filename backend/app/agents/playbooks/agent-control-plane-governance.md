---
name: agent-control-plane-governance
description: Apply operational control-plane UI and governance patterns (status vocabulary, monospace machine values, approval gates, budget/step bounds, and inline draft-preserving error recovery) inspired by Paperclip DESIGN.md when building agent workspaces.
---

# Agent Control Plane Governance & UI Patterns

Distilled from Paperclip (`paperclipai/paperclip` `DESIGN.md`) and adapted for OpportunityAI's bright-only design system:

## Core Operational Principles
1. **Operator Question Hierarchy:** Every control-plane screen answers in order: *what is happening, does it need me, what do I do about it.*
2. **Systematic Status Vocabulary:** Map execution states (`running`, `awaiting_approval`, `completed`, `failed`, `degraded`, `blocked`) consistently across badges, rows, and execution logs.
3. **Machine Values in Monospace:** Render run IDs, tool names, latency ms, timestamps, and step counters in `font-mono` with uniform formatting.
4. **Action-Named Controls & Bounded Approvals:** Buttons must state the exact action (`Confirm Rollover`, `Approve Request`) rather than generic `Submit`. Write actions emit an explicit confirmation card before mutation and use idempotency keys.
5. **Draft-Preserving Error Recovery:** Failed background refreshes or history fetches show an inline retry control without clearing user composer drafts or hiding already-loaded conversation state.
6. **Bounded Thread Loading:** Load recent messages + active run state first; keep older historical traces behind explicit expansion rather than fetching unbounded logs on page load.
