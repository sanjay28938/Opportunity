# OpportunityAI Agent System Implementation Plan

**Status:** Approved scope, batched execution
**Target:** `D:\Opportunity` Main app only
**Out of scope:** `D:\OpportunityAI` (unrelated demo), `D:\Opportunity-Pilot` (separate app)

---

## 1. Confirmed decisions

| Decision | Choice |
|---|---|
| Target | `D:\Opportunity` |
| Agent state storage | Isolated `backend/.runtime/agent_system.db` (no Main migration) |
| Local inference | Implement loopback provider; install Ollama + small 3B model + local embeddings |
| First-release writes | Two safe self-service tools, approval-gated; admin read-only |

Hard constraints: no weakening of auth/RBAC/tenant isolation/rate limits/sandboxing/headers; no Gemini/hosted AI; no arbitrary SQL/shell/browser; read-only by default; explicit approval for writes; audit; secret redaction; permission-aware retrieval; bright-only integrated UI.

---

## 2. Batches

### Batch A — Documentation and verified inventory ✅
- Phase 0 verification record.
- Architecture, knowledge map, tool permission matrix, implementation plan.
- Local AI infrastructure, model selection, runtime setup docs.

### Batch B — Backend foundation
- `backend/app/assistant/` package.
- `settings.py`: loopback-only model config, limits, feature flags.
- `db.py` + `models.py`: isolated agent DB (SQLite, WAL), idempotent `create_all`.
- `security.py`: role gate, tenant context, input caps, prompt-injection screening, secret redaction.
- `llm.py`: provider abstraction (Ollama → llama.cpp → deterministic), health, circuit breaker, timeouts.
- `GET /assistant/health` (role-gated).

### Batch C — Knowledge and tools
- `knowledge.py`: ingestion from curated documents and section-level verified docs; curated navigation/error catalogs; embeddings + keyword hybrid; permission-filtered scoring; citations; checksum re-index. Live curriculum/progress stays behind typed tools.
- `tools.py`: typed registry; read-only tools; two approval-gated writes.
- Deterministic embeddings fallback when no local embedding model is present.

### Batch D — Agents, orchestrator, API
- `agents.py`: eight specialists with prompts, tool allowlists, role allowlists, knowledge scopes.
- `orchestrator.py`: validation, injection screening, rate limit, routing, plan, read execution, approval creation, composition, audit, persistence.
- `approvals.py`: create/expire/approve/reject, idempotency.
- `api.py`: conversations, messages, approvals, health, model status.
- Register router additively in `app/main.py` without altering existing behavior.

### Batch E — Frontend workspace
- `frontend/src/app/assistant/page.tsx` (top-level route).
- `frontend/src/components/assistant/*` (thread, composer, sources, tool history, approval cards, status bar, conversation list).
- `api.ts`: `assistantApi` namespace; `types/index.ts`: assistant types.
- `routeSecurity.ts`: explicit three-role allowlist branch.
- `Navbar.tsx`: role-aware link for S/C/H.
- Reuse `MarkdownRenderer`, `Card`, `Button`, `Badge`, `AlertBanner`, `ConfirmModal`, `CodeContainer`, Lucide icons. Bright-only.

### Batch F — Verification and acceptance
- Backend tests: role gate, tenant isolation, tool schemas, approval lifecycle/idempotency, injection screening, RAG filtering/citations, audit, multi-step partial failure, model fallback, rate limit.
- Full backend regression (expect ≥738 passing + new tests).
- Frontend `npx tsc --noEmit`, `node --test` security tests, `npm run build`.
- Final acceptance report with honest model/runtime status.

---

## 3. File map

Backend:
```
backend/app/assistant/
  __init__.py
  settings.py
  db.py
  models.py
  security.py
  llm.py
  embeddings.py
  knowledge.py
  tools.py
  agents.py
  approvals.py
  orchestrator.py
  api.py
backend/tests/test_assistant_*.py
```

Frontend:
```
frontend/src/app/assistant/page.tsx
frontend/src/components/assistant/*
frontend/src/lib/api.ts            (add assistantApi)
frontend/src/types/index.ts        (add assistant types)
frontend/src/lib/routeSecurity.ts  (add allowlist branch)
frontend/src/components/Navbar.tsx (add links)
```

Docs:
```
docs/AGENT_SYSTEM_PHASE0_SECURITY_GATE_VERIFICATION.md
docs/AGENT_SYSTEM_ARCHITECTURE.md
docs/AGENT_PLATFORM_KNOWLEDGE_MAP.md
docs/AGENT_TOOL_PERMISSION_MATRIX.md
docs/AGENT_IMPLEMENTATION_PLAN.md
docs/LOCAL_AI_INFRASTRUCTURE.md
docs/MODEL_SELECTION_REPORT.md
docs/AI_RUNTIME_SETUP.md
docs/AGENT_SYSTEM_ACCEPTANCE_REPORT.md
```

---

## 4. Integration safety

- Router registration is additive; existing routers untouched.
- No Main DB migration; agent DB is separate.
- Existing auth dependencies reused; no new auth path.
- `AI_MOCK_MODE`, `ALLOW_UNSAFE_HOST_EXECUTION`, `ENVIRONMENT` unchanged.
- No Git commit/reset/clean/push/merge.
- Pilot untouched.

---

## 5. Definition of done

- All batches implemented and tested.
- Full backend suite green (baseline + new tests).
- Frontend typecheck, security tests, and production build pass.
- Every required doc present and accurate.
- Acceptance report states real model runtime status and remaining external gates.
- No fabricated success; partial/unavailable capabilities reported honestly.
