# OpportunityAI Agent System Architecture

**Status:** Implementation specification (Batch A)  
**Target:** `D:\Opportunity` Main application  
**Related:** `AGENT_PLATFORM_KNOWLEDGE_MAP.md`, `AGENT_TOOL_PERMISSION_MATRIX.md`, `AGENT_IMPLEMENTATION_PLAN.md`, `LOCAL_AI_INFRASTRUCTURE.md`

---

## 1. Purpose

The OpportunityAI Agent System is a locally hosted, role-aware multi-agent workspace integrated into the existing Main application. It explains the verified platform, diagnoses application and learning problems, retrieves sourced knowledge, guides users through permitted workflows, and executes a small set of explicitly approved actions through typed tools.

It is **not**:

- a replacement for existing pages or APIs,
- a general-purpose chatbot with unrestricted database or shell access,
- a hosted-model integration,
- a mechanism for crossing college/user boundaries,
- a claim that unverified academic content is authoritative.

---

## 2. High-level architecture

```text
┌──────────────────────────────────────────────────────────────────────┐
│ Next.js frontend — /assistant                                        │
│  - role-aware navigation                                              │
│  - conversation list, messages, plan timeline                         │
│  - sources, tool history, approval cards, model status                │
└──────────────────────────────┬───────────────────────────────────────┘
                               │ HTTPS/HTTP + Bearer JWT
┌──────────────────────────────▼───────────────────────────────────────┐
│ FastAPI — /assistant router                                           │
│  - get_current_user (existing JWT + token-version enforcement)        │
│  - explicit role allowlist: student / college_admin / head_admin      │
│  - request size, rate limit, prompt-injection screening               │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
┌──────────────────────────────▼───────────────────────────────────────┐
│ Central Orchestrator                                                  │
│  1. validate actor + tenant context                                   │
│  2. classify intent and route to specialist agent(s)                  │
│  3. retrieve permission-filtered knowledge                            │
│  4. build a typed, bounded plan                                       │
│  5. execute read-only tools automatically                             │
│  6. create approval records for sensitive writes                      │
│  7. compose answer with citations and honest partial-failure status   │
│  8. audit the turn                                                     │
└───────┬───────────────┬────────────────┬───────────────┬──────────────┘
        │               │                │               │
┌───────▼──────┐ ┌──────▼───────┐ ┌──────▼───────┐ ┌─────▼───────────┐
│ 8 specialist │ │ typed tool   │ │ permission-  │ │ local model      │
│ agents       │ │ registry     │ │ aware RAG    │ │ runtime          │
│              │ │              │ │              │ │ Ollama/llama.cpp │
│ Learning     │ │ read tools   │ │ curated docs │ │ loopback only    │
│ Website      │ │ write tools  │ │ route/schema │ │ fallback engine  │
│ Developer    │ │ approval +   │ │ curriculum   │ │ health/circuit   │
│ Academic     │ │ idempotency  │ │ citations    │ │ breaker          │
│ Security     │ │ audit        │ │ versioning   │ │                  │
│ Data         │ │              │ │              │ │                  │
│ Administration│ │             │ │              │ │                  │
│ Automation   │ │              │ │              │ │                  │
└───────┬──────┘ └──────┬───────┘ └──────┬───────┘ └─────┬────────────┘
        │               │                │               │
┌───────▼───────────────▼────────────────▼───────────────▼────────────┐
│ Main application (read/write through existing services and ORM)      │
│  - users, colleges, profiles, plans, curriculum, projects, audit     │
└─────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────┐
│ Isolated agent state DB — backend/.runtime/agent_system.db           │
│  conversations, messages, runs, tool calls, approvals, audit events, │
│  knowledge documents/chunks, rate events. No Main schema migration.  │
└─────────────────────────────────────────────────────────────────────┘
```

---

## 3. Core components

### 3.1 API gateway (`backend/app/assistant/api.py`)

- Prefix: `/assistant`
- All endpoints require a valid existing JWT via `get_current_user`.
- Every endpoint calls `ensure_agent_role`, which permits only `student`, `college_admin`, and `head_admin`.
- `hr`, `hr_pending`, legacy `admin`, and unauthenticated callers receive `403`/`401`.
- Request bodies are Pydantic models with `extra="forbid"`, length limits, and explicit fields.
- No endpoint accepts a client-supplied role, user ID for "self" operations, or tenant override.

### 3.2 Orchestrator (`backend/app/assistant/orchestrator.py`)

Responsibilities:

1. Validate and sanitize user input.
2. Screen for prompt-injection and unsafe-action patterns.
3. Apply per-user rate limits.
4. Load or create the conversation with ownership checks.
5. Route to one primary specialist and up to one supporting specialist.
6. Retrieve permission-filtered knowledge chunks.
7. Build a bounded plan (maximum steps and tool calls).
8. Execute only read-only tools automatically.
9. Create approval records for sensitive writes; never execute them directly.
10. Compose an answer using the local model when available, otherwise a deterministic composer.
11. Attach sources, tool runs, approvals, model status, warnings, and verified/suggested distinction.
12. Write an agent audit event and persist the assistant message.

### 3.3 Specialist agents (`backend/app/assistant/agents.py`)

| Agent | Primary responsibility | Default read tools |
|---|---|---|
| Learning | Explain concepts, code, assignments, mistakes, and debugging strategy | task instructions, curriculum search, own progress, knowledge search |
| Website | Explain pages, buttons, menus, forms, and navigation | navigation, knowledge search, own profile |
| Developer | Explain errors, API responses, logs, and probable causes | error explanation, platform health, knowledge search |
| Academic | Explain BCA/MCA structure, semesters, domains, prerequisites, progression | curriculum search, task instructions, own progress |
| Security | Explain authentication, authorization, safe behavior, and findings | audit summary (role-limited), error explanation, knowledge search |
| Data | Summarize permitted progress and platform reports, trends, anomalies | own progress, college summary, platform stats |
| Administration | Guide authorized college/head-admin workflows | college summary, platform stats, audit summary, navigation |
| Automation | Plan and execute approved multi-step workflows with honest partial-failure reporting | read tools plus approved self-service writes |

An agent is a configuration + behavior unit with its own system prompt, tool allowlist, role allowlist, knowledge scopes, and routing keywords. It cannot expand its own permissions or tools.

### 3.4 Typed tool registry (`backend/app/assistant/tools.py`)

Each tool declares:

- name and description,
- Pydantic input schema (`extra="forbid"`),
- required roles,
- read/write classification,
- confirmation requirement,
- tenant/ownership rule,
- timeout,
- handler,
- audit policy.

Tools never accept raw SQL, shell commands, arbitrary URLs, file paths, or browser control. Handlers use existing SQLAlchemy models/services and always apply server-side ownership filters.

### 3.5 Permission-aware RAG (`backend/app/assistant/knowledge.py`)

- Sources: curated verified documents (navigation, workflow, academic model, error catalog, security, role guides) plus section-level ingestion of `docs/AGENT_*.md`, `docs/LOCAL_AI_INFRASTRUCTURE.md` and `docs/AI_RUNTIME_SETUP.md`. Live curriculum and progress data is read through the typed tools rather than duplicated into the index.
- Each document has `visibility`, optional `college_id`, version, checksum, and source path.
- Visibility ranks: `public` < `student` < `college_admin` < `head_admin`.
- Retrieval filters by role and tenant **before** scoring.
- Scoring is hybrid: keyword/BM25-like overlap plus local embedding cosine similarity.
- Every answer lists source titles and paths; retrieved facts are separated from model suggestions.
- Re-indexing is checksum-based and available to head admins.

### 3.6 Local model runtime (`backend/app/assistant/llm.py`)

- Providers: Ollama, llama.cpp OpenAI-compatible server, deterministic fallback.
- Auto-detection order: Ollama → llama.cpp → deterministic.
- Base URLs must resolve to loopback unless an explicit remote-model override is enabled. The default is fail-closed.
- Health state is cached; failures open a circuit breaker.
- Bounded timeouts, retries, and output length.
- No Gemini, OpenAI, Anthropic, or other hosted API is ever called.
- If the model is unavailable, the orchestrator still answers from verified knowledge and tools and clearly marks the fallback.

### 3.7 Approval workflow

1. A write request produces an `AgentApproval` row with a redacted argument preview, expiry, and idempotency key.
2. The chat response returns `status="needs_approval"` and the approval card.
3. The user explicitly approves or rejects through a separate authenticated endpoint.
4. On approval, the orchestrator re-validates role, ownership, expiry, and tool schema, then executes once.
5. Repeated approvals return the existing result (idempotent).
6. Rejections execute nothing.
7. Sensitive writes also emit an existing `AuditLog` entry with no secrets.

The language model cannot approve its own action.

---

## 4. Data model (isolated agent DB)

| Table | Purpose | Key fields |
|---|---|---|
| `agent_conversations` | Conversation metadata | id, user_id, role, college_id, title, mode, agent_id, deleted_at |
| `agent_messages` | User/assistant messages | id, conversation_id, role, content, metadata_json |
| `agent_runs` | One orchestrated turn | id, conversation_id, user_id, role, college_id, agent_id, mode, status, plan_json, result_json |
| `agent_tool_calls` | Tool execution history | id, run_id, tool_name, status, args_json, result_json, duration_ms, approval_id |
| `agent_approvals` | Pending/approved/rejected actions | id, run_id, user_id, tool_name, args_json, status, expires_at, idempotency_key |
| `agent_audit_events` | Agent-level audit | id, user_id, role, college_id, action, details_json |
| `agent_knowledge_documents` | Source documents | id, source_path, title, kind, visibility, college_id, version, checksum |
| `agent_knowledge_chunks` | Retrieval chunks | id, document_id, chunk_index, text, embedding_json, metadata_json |
| `agent_rate_events` | Per-user rate accounting | id, user_id, created_at |

The agent DB is initialized idempotently with `create_all`. It is not part of the Main Alembic chain.

---

## 5. Permissions and tenant model

- **Student:** self-only progress, own profile, published curriculum, own projects, own notifications. Cannot supply another user ID. Cannot access college or head-admin reports.
- **College Admin:** own college only. Aggregates are filtered by `current_user.college_id`. No other college IDs accepted.
- **Head Admin:** platform-wide read summaries and audit summaries. Cross-college filters are explicit and validated.
- **HR / HR pending / legacy admin:** denied at the assistant boundary, even though those roles exist elsewhere in the Main app.

All authorization remains server-side. Tool handlers repeat ownership checks defensively.

---

## 6. Failure handling

| Failure | Behavior |
|---|---|
| Model unavailable | Deterministic answer from verified sources/tools; `model.fallback_used=true` |
| Model timeout | Bounded timeout, circuit breaker, fallback; warning returned |
| Tool timeout | Tool marked failed; other steps continue; partial status |
| Tool validation error | No write; safe error; audited |
| Retrieval empty | Answer states no verified source found; no invented citation |
| Write not approved | No mutation; approval pending or rejected |
| Approval expired | No mutation; user must create a new request |
| Unauthorized role/tenant | 403; no data returned |
| Prompt injection | High-risk request refused or constrained; audited |
| Duplicate approval | Idempotent result returned; no second mutation |

---

## 7. Frontend integration

- Route: top-level `/assistant`.
- Middleware: explicit allowlist for `student`, `college_admin`, `head_admin`.
- Navbar: role-specific link for all three roles.
- Reuses: `MarkdownRenderer`, `Card`, `Button`, `Badge`, `AlertBanner`, `ConfirmModal`, `CodeContainer`, Lucide icons.
- Bright-only theme; no dark mode.
- Features: conversation list, new/delete conversation, message thread, agent selector, Explain/Execute mode, plan progress, tool history, sources, approval cards, model status, retry/failure messages.
- No unsafe HTML rendering.

---

## 8. Security invariants

1. Role and tenant come from the authenticated database user, never the request body.
2. Read-only by default.
3. No arbitrary SQL, shell, filesystem, or browser execution.
4. No secret exposure; outputs are redacted.
5. Prompt-injection content is treated as untrusted data.
6. Retrieval is permission-filtered before scoring.
7. The model cannot approve or execute its own writes.
8. Every tool call and approval is audited.
9. Rate limits and input caps are enforced server-side.
10. Existing Main security controls are never disabled or weakened.
