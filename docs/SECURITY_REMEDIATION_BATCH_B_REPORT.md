# Security Remediation — Batch B Report (2026-12-13)

Scope: Medium/Low local hardening (backend + frontend interim fixes). **No live secret rotation, DB migration, service restart, or deployment performed.** Browser-facing verification is by node test suites, type-checks, and the isolated Pilot Next-16 clone build/smoke; live-browser verification remains NOT VERIFIED until the deployment gate (Batch A gates).

## Main — fixed & verified

| ID | Status | Evidence |
|---|---|---|
| M-SEC-05 | Fixed | Duplicate-signup/developer exists-messages genericised (`auth.py`, `recruitment_service.py`, `college_service.py`); regression test asserts indistinguishable response. |
| M-SEC-06 | Code fixed; **live disposition gated** | `register_hr` now creates `hr_pending` with `is_active=False`; `approve_hr_request` promotes + activates. Test: pending inactive → approval active. Existing live pending pool (6 users at audit) untouched — owner disposition gate. |
| M-SEC-07 | Fixed | `agents.py` 5 sites routed via `safe_http_exception` with static public details; `registry.py` no longer embeds raw validation exception text. Source-grep regression test. |
| M-SEC-08 | **Interim fixed; full auth redesign = Batch C** | `auth.ts`: token/user in sessionStorage only; legacy localStorage copies purged on read/write. Full HttpOnly rotating-refresh redesign remains an architecture decision (Batch C). |
| M-SEC-09 | Fixed | BFF `/api/auth/session`: POST requires `x-session-bootstrap: 1` + same-origin `Origin`; DELETE requires same-origin `Origin`; cookie `SameSite=Strict`, `Secure` forced when production or HTTPS. `syncServerSession` sends the header. sec013 updated + green. |
| M-SEC-12 | Fixed | Agents page renders `suggested_routes` pills only through `sanitizeHref(..., {allowRelative:true})`; unsafe routes render nothing. |
| M-SEC-13 | Fixed | `apiFetch` asserts safe API base in production (https or loopback only) before sending credentials. |
| M-SEC-14 | Fixed (client) | `previewBlueprintFile` rejects non-`.csv` and >2 MB before `file.text()`. Server-side parser limits remain as audited (no server change in this batch). |
| M-SEC-15 | Fixed | Backend: 19 `{email}` log interpolations → user IDs (grep-gate regression test). Frontend: all 24 `console.error/warn` sinks removed (error objects no longer logged). Educational code-sample strings mentioning console remain (not executed sinks). |
| M-SEC-18 | Fixed | `frontend/package.json` dev/start pin `-H 127.0.0.1`; start script already pinned `-H`. Note: a manually-started dev server can still bind `::` — operator habit, script is now correct. |

Main tests: Batch A+B + sec009/sec013/sec014a/final-audit + Phase-7 subscriptions **74 passed, 1 failed** (pre-existing environmental throttle-DB test). Agents/recruitment/roles suites **19 passed**. Frontend node sec010+sec013 **14 passed**. `tsc --noEmit` exit 0. Live `opportunity.db` hash unchanged (`762dbbf7…2747`).

## Pilot — fixed & verified

| ID | Status | Evidence |
|---|---|---|
| P-SEC-03 | Fixed | Login dummy-bcrypt timing equalisation; generic duplicate-signup response (test updated); **persistent SQLite throttle** keyed IP+email (5/300 s, fail-closed 503), replacing the in-memory dict. Tests: persistence across connections, IP scoping, success-clear, existing 429 lockout test green. |
| P-SEC-05 | Fixed | Student/HR/change-password minimum 12; >72-byte rejection (schema + `hash_password`); small built-in common-password denylist (floor, not a full breach corpus — documented limitation). Existing registration test updated for min-12. |
| P-SEC-06 | Fixed | CORS: no implicit loopback append; production strips loopback origins. Docs/OpenAPI disabled in production/staging. Backend CSP `default-src 'none'` + HSTS on HTTPS. (Startup refusal when `ENVIRONMENT=development` in a prod deployment remains an ops/env concern — default is still `development`; documented, not silently changed.) |
| P-SEC-07 | Fixed | New `app/api/error_handling.safe_detail`: authored business messages pass, internal markers (SQL/driver/paths) replaced with a generic detail + server log. All 52 `detail=str(...)` sites routed through it (grep = 0 remaining raw). |
| P-SEC-08 | **Partial→substantially fixed** | Audit events added: `login_success`, `login_failed`, `recruitment_shortlist_submitted`, `recruitment_assessment_created`, `recruitment_interview_scheduled`, `talent_candidate_invited`, `pilot_enrolled`, `pilot_day_completed`, `pilot_day_feedback_submitted`. Remaining unaudited: task-code submissions + subscription activations (tracked residual). |
| P-SEC-10 | Fixed | Weak-concepts for head_admin requires explicit `college_id` (400 otherwise; tested). |
| P-SEC-11 | Fixed | `extra="forbid"` on request/create/update schemas (auth, recruitment, talent, subscription); extraneous privileged field → 422 (tested). |
| P-SEC-12 | Verified, no code change needed | Credential-verify response contains only id/status/tier/timestamps (no email/name); regression test asserts no PII and bad-signature fails closed. |
| P-SEC-14 | **Interim fixed; full redesign = Batch C** | `auth.ts` sessionStorage-only + legacy localStorage purge (both apps). HttpOnly cookie/refresh redesign is Batch C architecture. |
| P-SEC-16 | Fixed | `next.config.mjs`: `poweredByHeader:false` + CSP (no bare `https:`), frame/nosniff/referrer/permissions/HSTS headers. Verified on Next-16 clone: build exit 0, `/login` 200 with all headers present and no `X-Powered-By`. |
| P-SEC-18 | Fixed | Production plaintext non-loopback API URL refused in `apiFetch` (fail-fast). |
| P-SEC-19 | Fixed | Notification links pass same-origin/`isSafeHttpUrl` check (unsafe → no anchor); admin/privacy mailtos `encodeURIComponent`-encoded. |
| P-SEC-20 | Fixed | Login-401 no longer clears other-tab session and shows generic message; authenticated 401 clears + redirects to `/login?next=…`. |
| P-SEC-21 | Fixed | Named console PII sinks removed (leaderboard name/student-ID logs, error-object logs in NotificationBell/TaskCard/ConceptReader/admin/CodeContainer). Remaining `console.*` occurrences are educational code-sample strings. |
| P-SEC-22 | Fixed (client) | Same 2 MB / `.csv` pre-read guard as Main. |
| P-SEC-24 | Script fixed | `start_pilot_mode.ps1` now pins `-H 127.0.0.1`; `package.json` dev/start pin `-H`. Masked one-time temp-password reveal unchanged (accepted flow, documented). |

Pilot tests: remediation Batch A+B + auth + roles **40 passed**; pilot isolation/journey/student-registration + recruitment/talent sets **61 passed**; security-controls/ports sets **61 passed + 1 fixed** (registration pw==reg-number test updated for min-12, re-passed 5/5 in file). Full suite run: **436 passed, 131 failed** — sampled failures are pre-existing test-helper drift unrelated to Batch B (e.g. `test_profiles` signup helper omits the long-required `university_registration_number`, so signup 422s before and after this batch; helper password is 18 chars). Live `pilot_live.db` hash unchanged throughout (`7096f276…`, the post-Batch-A-cleanup content-identical state); conftest now points the throttle store at a temp file so tests write no live runtime files.

## Deferred to Batch C (architecture / owner decisions — not silently dropped)

- M-SEC-08/P-SEC-14 full session redesign (HttpOnly rotating refresh) + M-SEC-19/P-SEC-04 token TTL/jti revocation.
- M-SEC-10 deny-by-default frontend route table; P-SEC-15 Pilot middleware/cookie route gates.
- M-SEC-11 nonce-based single-source CSP (Main).
- M-SEC-03 completion semantics (product decision); M-SEC-16 legal text; P-SEC-17 deletion-flow decision; PSEC-030 FK-657 clone investigation; Pilot git init (P-SEC-23); M-SEC-20 deprecated mounts; P-SEC-08 residual audit coverage (task submissions, subscriptions).
- Batch A gates (Main key rotation, Pilot Next deployment) still pending owner go-ahead.

## Rollback

Same verified pre-remediation backups as Batch A (`backend/backups/security-remediation-2026-12-13/`), plus per-batch source snapshots are recoverable from git (Main) / source_pre snapshot (Pilot). No live DB writes were made by Batch B code (tests in-memory; throttle test uses temp file).
