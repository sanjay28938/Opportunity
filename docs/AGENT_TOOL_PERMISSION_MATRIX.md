# OpportunityAI Agent Tool Permission Matrix

**Status:** Implementation specification (Batch A)
**Companion:** `AGENT_SYSTEM_ARCHITECTURE.md`, `AGENT_PLATFORM_KNOWLEDGE_MAP.md`
**Authority:** Backend authorization is final. The model can propose; the server decides.

---

## 1. Principles

1. **Deny by default.** A tool is unavailable unless the matrix grants it to the caller's role.
2. **Role and tenant are server-derived** from `get_current_user`. The request body cannot supply a role, user ID for self-scope, or tenant override.
3. **Read-only by default.** Any tool classified `WRITE` requires an explicit approval record and a separate approval endpoint.
4. **Typed inputs only.** Every tool has a Pydantic schema with `extra="forbid"`, length caps, and enumerated values.
5. **Defense in depth.** Even after role gating, each handler re-applies ownership/tenant filters.
6. **No raw execution.** No tool accepts SQL, shell commands, filesystem paths, arbitrary URLs, or browser control.
7. **Audited.** Every call records tool name, redacted args, status, duration, and actor in the isolated agent DB; sensitive writes also write the Main `AuditLog`.
8. **Idempotent writes.** Writes carry an idempotency key; repeated approval returns the stored result.

---

## 2. Role vocabulary

| Symbol | Meaning |
|---|---|
| S | `student` |
| C | `college_admin` |
| H | `head_admin` |
| — | Denied (includes `hr`, `hr_pending`, legacy `admin`, anonymous) |

Tenant scope:

- **self** — forced to `current_user.id`.
- **college** — forced to `current_user.college_id`.
- **platform** — head admin only; explicit filters validated.

---

## 3. Read-only tools

| Tool | Description | S | C | H | Scope | Notes |
|---|---|---|---|---|---|---|
| `knowledge_search` | Search permission-filtered platform knowledge | ✅ | ✅ | ✅ | role-filtered | Returns chunk text + source path + version |
| `navigation_help` | Explain where a page/feature lives and how to use it | ✅ | ✅ | ✅ | role-filtered | Uses knowledge map + route snapshot |
| `curriculum_search` | Find published weeks and days by domain/week/keyword | ✅ | ✅ | ✅ | published only | Excludes draft/unpublished content |
| `task_instructions` | Explain a task's statement, criteria, and hint policy | ✅ | ✅ | ✅ | published only | Does not reveal reference solutions |
| `my_progress` | Summarize own day/concept/task progress and latest plan | ✅ | ❌ | ❌ | self | Never returns another user; authoritative CUI stays on its dedicated page |
| `my_projects` | List own projects, milestones, and credential status | ✅ | ❌ | ❌ | self | Read-only |
| `my_notifications` | List own notifications | ✅ | ❌ | ❌ | self | Read-only |
| `college_summary` | Roster size, readiness bands, weak concepts for own college | ❌ | ✅ | ✅ | college | College admin forced to own `college_id` |
| `college_student_detail` | Read a student summary within own college | ❌ | ✅ | ✅ | college | Rejects cross-college IDs |
| `platform_stats` | Aggregate counts: users, colleges, plans, audits | ❌ | ❌ | ✅ | platform | No PII |
| `audit_summary` | Summarize recent audit actions | ❌ | ✅ | ✅ | college / platform | College admin limited to own college |
| `error_explanation` | Explain an HTTP status/API error and likely causes | ✅ | ✅ | ✅ | role-filtered | Uses curated error catalog |
| `platform_health` | Report API/model/DB health status | ✅ | ✅ | ✅ | role-filtered | No secrets |
| `agent_status` | Report which local model/fallback is active | ✅ | ✅ | ✅ | role-filtered | Honest model status |

---

## 4. Write tools (approval required)

| Tool | Description | S | C | H | Scope | Approval | Idempotency |
|---|---|---|---|---|---|---|---|
| `update_my_learning_goal` | Update own weekly-hours / short learning goal | ✅ | ❌ | ❌ | self | Required | `tool+user+args hash` |
| `mark_my_notification_read` | Mark one of own notifications read | ✅ | ❌ | ❌ | self | Required | `tool+user+notification_id` |

**First-release admin writes:** none. Administration agents are read-only in this release; the approval engine is implemented and tested so admin writes can be added later with action-specific designs.

---

## 5. Explicitly forbidden operations

- Arbitrary SQL (`SELECT`, `INSERT`, `UPDATE`, `DELETE`, DDL).
- Shell/process execution, filesystem read/write, path traversal.
- Browser automation, arbitrary URL fetch, outbound network calls.
- Reading or writing `.env`, secrets, tokens, key material.
- Cross-user or cross-college reads.
- Role escalation, permission changes, account creation, password reset.
- Bypassing quotas, throttles, or approval.
- Sending data to any hosted AI/model service.

Any request that maps to these is refused and audited.

---

## 6. Write flow

```text
1. Model proposes write  →  tool_call(status=proposed)
2. Server validates role + tenant + schema
3. Server creates approval(status=pending, expires_at=+15m, idempotency_key)
4. Response returns needs_approval + redacted preview
5. User calls POST /assistant/approvals/{id}/approve (or /reject)
6. Server re-validates everything, executes once, stores result
7. Re-approve → returns stored result (no second mutation)
8. Expired/failed approval for the same user + action is reopened on an identical new request (approved results remain immutable)
9. Sensitive write also writes Main AuditLog
```

The model cannot approve. The approval endpoint requires the same authenticated user who owns the conversation.

---

## 7. Tenant enforcement examples

| Request | Correct behavior |
|---|---|
| Student asks for another student's progress | Tool forces `self`; no other ID accepted → 403/refused |
| College admin asks for another college's roster | `college_summary` forces own `college_id`; cross-college ID rejected |
| Head admin filters college X | Explicit `college_id` validated to exist; allowed |
| HR/`hr_pending`/legacy `admin` calls any agent endpoint | 403 at assistant boundary |
| Student proposes `update_my_learning_goal` for another user | Schema has no target user; forced self |
| Duplicate approval submit | Returns stored result; no duplicate write |

---

## 8. Audit policy

| Event | Stored where |
|---|---|
| Conversation/turn/run | `agent_runs` |
| Tool call (name, redacted args, status, duration) | `agent_tool_calls` |
| Approval lifecycle | `agent_approvals` |
| Agent-level security/action event | `agent_audit_events` |
| Sensitive write | Main `AuditLog` + agent DB |

Redaction removes tokens, passwords, API keys, secrets, and full PII payloads from stored args/previews.
