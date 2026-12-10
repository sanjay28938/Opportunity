# OpportunityAI Local Agent System — Acceptance Report

**Date:** 2026-12-10
**Target:** `D:\Opportunity` (Main application)
**Status:** Implemented and integrated; verification results recorded below
**Companion docs:** `AGENT_SYSTEM_ARCHITECTURE.md`, `AGENT_PLATFORM_KNOWLEDGE_MAP.md`, `AGENT_TOOL_PERMISSION_MATRIX.md`, `AGENT_IMPLEMENTATION_PLAN.md`, `LOCAL_AI_INFRASTRUCTURE.md`, `MODEL_SELECTION_REPORT.md`, `AI_RUNTIME_SETUP.md`, `AGENT_SYSTEM_PHASE0_SECURITY_GATE_VERIFICATION.md`

---

## 1. What was delivered

### 1.1 Backend (`backend/app/assistant/`)

| Module | Responsibility |
|---|---|
| `settings.py` | Isolated `AGENT_*` settings, loopback-only model URL validation, limits, approval TTL |
| `db.py` | Dedicated SQLite engine for `backend/.runtime/agent_system.db` (WAL, FK, busy timeout); protected-filename guard; test reset helper |
| `models.py` | Agent-only tables: conversations, messages, runs, tool calls, approvals, audit events, knowledge documents/chunks, rate events |
| `security.py` | Server-derived `TenantContext`, three-role gate, injection/forbidden-capability screening, secret redaction, per-user rate limit, college filter helper |
| `llm.py` | Loopback-only provider abstraction: Ollama → llama.cpp → deterministic fallback; health cache, circuit breaker, timeouts, output hygiene |
| `embeddings.py` | Ollama embeddings when available; deterministic hashed embeddings otherwise; cosine + keyword scoring |
| `knowledge.py` | Curated + section-level doc ingestion, checksum re-index, visibility/tenant filtering before scoring, citations |
| `tools.py` | 16 typed tools with `extra="forbid"` schemas, role allowlists, handlers that re-apply ownership/tenant filters; read/write split |
| `agents.py` | Eight specialist agents with role-scoped prompts, tool allowlists and deterministic routing |
| `orchestrator.py` | Turn lifecycle: screening, run/message persistence, routing, retrieval, read tools, approval proposals, model composition, audit |
| `approvals.py` | Create/expire/approve/reject with idempotency key, TTL, same-user execution, stored results |
| `audit.py` | Agent audit events with redacted details |
| `api.py` | 11 `/assistant` endpoints; startup warm-up; approval status hydration for the UI |

Router registration in `backend/app/main.py` is additive; no existing router, dependency, header, RBAC, rate-limit, sandbox or migration behaviour was changed. No Alembic migration was added and the Main database schema is untouched.

### 1.2 Frontend (`frontend/src/`)

- `app/assistant/page.tsx` — top-level `/assistant` workspace: conversation list, thread, mode switch (Explain/Execute), specialist selector, role-aware starter prompts, approved-action cards, safety panel.
- `components/assistant/StatusBar.tsx` — honest local model / embedding / knowledge / tool status.
- `components/assistant/MessageBubble.tsx` — markdown answers, agent/status badges, warnings, tool activity, verified sources, approval cards.
- `components/assistant/ApprovalCard.tsx` — explicit Approve/Reject with status and error surface.
- `types/assistant.ts` + `types/index.ts` — typed API contract.
- `lib/api.ts` — `assistantApi` namespace using the existing authenticated `apiFetch`.
- `lib/routeSecurity.ts` — explicit `/assistant` allowlist: `student`, `college_admin`, `head_admin`.
- `components/Navbar.tsx` — role-aware “AI Assistant” links (Lucide `Bot`) for all three roles only.

The UI is bright-only, reuses existing design tokens/components, and is mounted inside the existing authenticated application shell.

### 1.3 Documentation

All required documents exist and were reconciled with the implementation:

- `AGENT_SYSTEM_PHASE0_SECURITY_GATE_VERIFICATION.md`
- `AGENT_SYSTEM_ARCHITECTURE.md`
- `AGENT_PLATFORM_KNOWLEDGE_MAP.md`
- `AGENT_TOOL_PERMISSION_MATRIX.md`
- `AGENT_IMPLEMENTATION_PLAN.md`
- `LOCAL_AI_INFRASTRUCTURE.md`
- `MODEL_SELECTION_REPORT.md`
- `AI_RUNTIME_SETUP.md`
- `AGENT_SYSTEM_ACCEPTANCE_REPORT.md` (this document)

### 1.4 Installed agent skills

The four requested GitHub skill repositories were cloned to a temporary directory and every `SKILL.md`-containing folder was installed into `D:\Opportunity\.agents\skills\`:

| Source | Skill folders |
|---|---|
| `affaan-m/ECC` | 1,089 |
| `nextlevelbuilder/ui-ux-pro-max-skill` | 13 |
| `sickn33/agentic-awesome-skills` | 10,864 |
| `paperclipai/paperclip` | 86 |
| **Total copied** | **12,052** (38,891 files, 0 errors) |

Existing `.agents/skills/unslop` was preserved; the directory now holds 12,053 skill folders (492 MB), each with `SKILL.md` at the first level. Because 3,603 skill basenames collide across these repositories, names are namespaced as `<repo-code>__<relative-path>` (`ecc__`, `uiux__`, `aas__`, `pc__`) so no skill is overwritten. The cloned repositories themselves remain outside the application tree in the temp directory.

---

## 2. Security controls

| Control | Implementation | Verification |
|---|---|---|
| Role gate | `ensure_agent_role` allows only active `student`, `college_admin`, `head_admin`; `hr`, `hr_pending`, legacy `admin`, anonymous denied | `test_hr_and_legacy_admin_are_denied` |
| Tenant isolation | College admin tools force `ctx.college_id`; cross-college student lookup rejected | `test_college_admin_cross_college_access_is_denied`, `test_college_admin_cannot_read_platform_stats` |
| Conversation ownership | Every read/write checks `conversation.user_id`; foreign IDs return 404 | `test_conversation_ownership_is_enforced` |
| Approval ownership | Only the owning user can approve/reject; foreign approval returns 404 | `test_approval_cannot_be_approved_by_another_user` |
| Read-only default | `run_tool` rejects write tools; `execute_write` is only called by the approval service | `test_write_tool_cannot_bypass_approval` |
| Writes gated | `update_my_learning_goal` / `mark_my_notification_read` create pending approvals with TTL | `test_write_requires_approval_and_is_idempotent`, `test_rejected_approval_executes_nothing` |
| Idempotency | Re-approving returns the stored result; no second mutation | `test_write_requires_approval_and_is_idempotent` |
| Expiry recovery | An expired approval for the same action is reopened on an identical new request | `test_expired_approval_can_be_reopened` |
| Prompt injection | Explicit instruction-override patterns refused and audited | `test_prompt_injection_is_refused` |
| Forbidden capability | SQL/DDL/shell/secret/URL-fetch requests refused | `test_sql_request_is_refused` |
| Typed schemas | Pydantic `extra="forbid"`; unknown fields rejected | `test_tool_schema_rejects_extra_fields` |
| Retrieval filtering | Visibility/tenant filter applied before scoring; head-admin docs never reach students | `test_retrieval_filters_head_admin_knowledge_from_students` |
| Knowledge admin | `/assistant/knowledge/*` requires `head_admin` | `test_student_cannot_read_knowledge_admin_endpoint` |
| Rate limit | Per-user one-minute window in isolated DB | `test_rate_limit_is_enforced` |
| Routing scope | Administration agent unavailable to students | `test_agent_routing_respects_role` |
| Route policy | `/assistant` allowlist added to edge middleware policy | SEC-013 Node test |
| Secret handling | Input/tool args/audit redaction; model URL fail-closed to loopback | `security.py`, `llm.py`; covered by suite |

Focused assistant suite: **20 passed** (`backend/tests/test_assistant_system.py`), including the embedding batching/fallback regression test.

---

## 3. Verification results

| Check | Command | Result |
|---|---|---|
| Focused assistant tests | `venv/Scripts/python.exe -m pytest tests/test_assistant_system.py -q -rs` | **20 passed, 1 warning** |
| Full backend regression | `venv/Scripts/python.exe -m pytest tests -q -rs` | **758 passed, 1 warning** (591 s; log `pytest_final4.log`) |
| Frontend typecheck | `npx tsc --noEmit` | **passed, no errors** |
| Frontend security tests | `node --test tests/sec010.test.mjs tests/sec013.test.mjs` | **passed (SEC-013 now asserts the `/assistant` allowlist)** |
| Production build | `npm run build` | **passed; `/assistant` route emitted** |
| OpenAPI integration | `app.openapi()` | **243 paths total, 11 under `/assistant`** |
| Main DB integrity | `PRAGMA integrity_check` | **ok** (Phase 0 gate, unchanged) |
| Main DB `foreign_key_check` | — | **6 pre-existing violations** in `task_hints` (task_id 732/733 does not exist in `day_tasks`); present before this work, untouched (no destructive migration allowed) |
| Alembic head | — | `025_auth_token_revocation` (unchanged) |
| Pilot app | — | untouched (`D:\Opportunity-Pilot`) |

---

## 4. Local model runtime status

**Runtime installed during this verification** (2026-12-10):

- Ollama `0.40.21`, started from the GitHub release zip `ollama-windows-amd64.zip` (extracted to `C:\Users\sanju\AppData\Local\Programs\Ollama`), listening on loopback `http://127.0.0.1:11434` only (`OLLAMA_NO_CLOUD=1`, no hosted model service contacted).
- Both models pulled and resident in VRAM: `qwen2.5:3b-instruct` (1.9 GB, `Q4_K_M`) and `nomic-embed-text` (274 MB, `F16`). See `docs/AI_RUNTIME_SETUP.md`.
- The binary is not on the machine PATH (registry write was denied); invoke it as `%LOCALAPPDATA%\Programs\Ollama\ollama.exe` or prefix `PATH` with that directory.

**Measured status on a clean agent DB (`GET /assistant/health`):**

```json
{
  "model": { "provider": "ollama", "model": "qwen2.5:3b-instruct",
             "model_available": true, "fallback_active": false,
             "base_url": "http://127.0.0.1:11434", "loopback": true },
  "embedding": { "model": "nomic-embed-text", "backend": "ollama", "model_available": true },
  "knowledge": { "documents": 59, "chunks": 104 }
}
```

Live turn over HTTP: `200`, `status=completed`, routed agent `website`, model latency **1531 ms**, verified sources cited (`agent://navigation`, `docs/AGENT_PLATFORM_KNOWLEDGE_MAP.md#5` and `#8`, `agent://student-workflow`), no warnings; conversation cleanup returned `200`. The student health payload reports `tools: 12` and seven agents — the role-visible subsets of the 16 defined tools and eight defined agents (the administration agent is intentionally withheld from students).

**Cold-start behaviour (honest):** the first `qwen2.5:3b-instruct` load on this host took ~196 s (GPU discovery watchdog plus model load); warm generation is ~12 s and in-application generation ~1.5 s. The app's per-request model timeout is 30 s, so a cold runtime is expected to fall back until the model is resident. Pre-warm with `ollama run qwen2.5:3b-instruct` (and one embedding request) before accepting live traffic. Embedding generation was changed to bounded batches of 24 chunks so a full 104-chunk index completes within the per-call timeout instead of silently falling back; covered by `test_ollama_embeddings_are_batched_and_fall_back_on_failure`.

Fallback behaviour is also verified and mandatory: with no local model runtime reachable the orchestrator answered from permission-filtered knowledge and typed tool results, marked `fallback_active: true`, and reported the deterministic embedding backend. No hosted AI service is contacted in either mode.

---

## 5. Known deviations and limitations (honest)

1. **Route/OpenAPI snapshot is not ingested into RAG.** Navigation and API guidance come from the curated knowledge map and role guides; live platform data is read through typed tools. The architecture/plan docs were corrected to match this.
2. **Agent administration is read-only in this release.** The approval engine exists and is tested, but only two self-service student writes are exposed, as decided.
3. **Embedding backend change requires re-index.** If Ollama is installed after the index was first built with deterministic embeddings, run `POST /assistant/knowledge/reindex` as head admin (or delete `.runtime/agent_system.db` in development) so semantic scores use the model vectors. Keyword scoring remains functional in between.
4. **Approval previews are redacted by design.** Stored/displayed tool arguments are secret-redacted; writes whose arguments genuinely contain secret-like text would be executed from the redacted form. Current write tools accept only numeric hours/IDs and a short goal, so the risk is bounded; future write tools must keep secrets out of arguments.
5. **External/owner gates remain** for SEC-008/009/015 as recorded in the Phase 0 verification (deployment-level controls outside this code change). They are not weakened or bypassed.
6. **Ollama installation is machine-level.** The runtime installer and model downloads are external artefacts; the application remains functional without them through the deterministic fallback.

---

## 6. Operations

Enable/disable:

```dotenv
AGENT_ENABLED=true
AGENT_MODEL_PROVIDER=auto          # auto | ollama | llamacpp | deterministic
AGENT_MODEL_BASE_URL=http://127.0.0.1:11434
AGENT_MODEL_NAME=qwen2.5:3b-instruct
AGENT_EMBEDDING_MODEL=nomic-embed-text
```

- State DB: `backend/.runtime/agent_system.db` (git-ignored via `.runtime/`).
- Startup warm-up indexes knowledge best-effort; it is skipped inside pytest and never blocks startup on failure.
- Knowledge re-index: `POST /assistant/knowledge/reindex` (head admin).
- Health: `GET /assistant/health` (three roles).
- To roll back the feature without touching data: set `AGENT_ENABLED=false` (endpoints return 503; other platform behaviour is unchanged) or remove the additive router import/registration.

---

## 7. Definition-of-done check

- [x] Backend foundation, knowledge/RAG, tools, approvals, orchestrator, API.
- [x] Additive router integration; no Main schema migration.
- [x] Frontend workspace, typed client, route allowlist, navbar links.
- [x] Required documentation set.
- [x] Focused backend tests for role, tenant, ownership, tools, approvals, idempotency, injection, RAG, rate limit.
- [x] Frontend typecheck, security tests, production build.
- [x] Full backend regression green — **758 passed, 1 warning** (`pytest_final4.log`)
- [x] Honest fallback/runtime reporting.
