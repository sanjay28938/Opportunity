# Security Remediation — Batch C Decision Documents (2026-12-13)

Status key: **PROPOSED** = awaiting owner decision; nothing in this document is executed against live data. Code-only Batch C fixes are in `SECURITY_REMEDIATION_BATCH_C_REPORT.md`.

---

## 1. FK-657 orphan repair proposal (PSEC-030 · Pilot) + Main 6 orphan hints

**Clone evidence (read-only clone of live Pilot DB; live untouched, hash `7096f276…` throughout):**
- `PRAGMA integrity_check = ok`; `PRAGMA foreign_keys` default **0** (SQLite default — root cause confirmed in `backend/app/database.py`, which set only `check_same_thread`).
- 657 violations: **656** `quick_check_questions` rows referencing **440 distinct missing `concepts.id`** values + **1** `diagnostic_tests` row (id 1, `test_set_id=1`; `test_sets` is empty, domains/users for that row exist).
- Clone experiments with `PRAGMA foreign_keys=ON`: orphan INSERT rejected (`FOREIGN KEY constraint failed`); DELETE of a concept cascades to its questions (declared `ON DELETE CASCADE` works). FK enforcement code is now in both apps' `database.py` (Batch C, code-only; effective at next gated restart).
- Source-of-truth check: of the 440 missing concept IDs, only **16** have definitions in Pilot version-controlled curriculum JSON; most (e.g. `d10_w1d1_c1`) exist only in the quick-check question JSON / frontend catalog. There is no backend-authoritative concept definition for the majority.
- Reachability: Pilot grading goes through `validate_student_quick_check_access` before `grade_quick_check_answer`, so orphan questions are **expected unreachable** — to be confirmed on the clone with an enrolled test student before any live repair (approval step 1 below).

**Severity settlement:** Dec-11 rated HIGH; Dec-13 audit treated it as integrity debt. Clone evidence supports **Medium integrity debt** (no demonstrated auth bypass; data unreachable through gated paths), escalating only if clone reachability testing proves otherwise. FK-ON code fix prevents recurrence regardless.

**Options:**
- **A (recommended, if curriculum owner confirms these concepts are not intended Pilot content):** in an approved window — fresh backup → clone dry-run (confirm unreachable + check dependent history tables keyed by `question_id`/`concept_id`) → delete only orphan rows:
  - Pilot: `DELETE FROM quick_check_questions WHERE concept_id NOT IN (SELECT id FROM concepts);` (656 rows) and the single orphan `diagnostic_tests` row after confirming no dependents.
  - Main: `DELETE FROM task_hints WHERE task_id NOT IN (SELECT id FROM day_tasks);` (6 rows, all `task_id=732`).
  - Verify: `foreign_key_check = 0`, `integrity_check = ok`, row-count diff limited to exactly those rows.
- **B (content-preserving):** seed the 440 missing concepts from an owner-designated authoritative source. Blocked today: no such source exists in the Pilot repo for most IDs; fabricating placeholder concepts is explicitly not recommended.
- **C:** keep orphans, rely on FK-ON going forward. Leaves integrity debt + scanner noise; acceptable only as a signed residual.

**Decision needed:** owner/curriculum owner picks A/B/C. No live repair before approval (standing R7/R8 gate).

## 2. Completion semantics (M-SEC-03 · Main, Medium, product decision)

**Current code (confirmed):** `complete_concept_for_student` sets `completed` unconditionally (`curriculum_service.py:1088-1122`); task submission sets `self_check_passed=True` and returns the reference solution without grading (`:1419-1432`; graded path exists separately at `:1541`); reflection submission marks the whole day completed (`:1705-1716`); plan-step activity completes on any text (`activity_service.py:47-50`); adaptive tier accepts client-supplied `latest_score` (`adaptive.py:117-123`). Pilot already implements the stricter server-derived pattern (`complete_pilot_concept` requires recorded quick-check mastery).

**Options:**
- **A (recommended): server-derived completion (Pilot parity).** Concept completion requires server-recorded passing quick-check evidence; task completion/reference-solution reveal gated on graded result; reflection saves reflection only — day completion derived from concept+task evidence; activity step completes on graded outcome; adaptive tier computed from server attempt history (client `latest_score` removed/ignored).
- **B:** keep lenient semantics, label progress "self-reported", exclude from evidence/credential exports. Integrity debt remains.
- **C (hybrid):** gate solution reveal + adaptive tier server-side now; keep lenient completion but flag legacy/self-reported completions in evidence contexts.

**Backfill stance (either way):** existing inflated completions are **not** rewritten or deleted without a separate approved data operation; at most they are marked unverified for evidence purposes.

**Decision needed:** product owner selects A/B/C + backfill stance. Implementation then lands with Pilot-parity regression tests (completion without graded evidence leaves progress unchanged).

## 3. Session architecture ADR (M-SEC-08 full · M-SEC-19 · P-SEC-04 · P-SEC-14 full · P-SEC-15) — PROPOSED

Interim (done, Batch B): sessionStorage-only tokens + legacy purge; Main BFF cookie hardened. JS-readable tokens remain exposable by XSS until this ADR lands.

**Recommended design:**
- Access token: 15-minute TTL, memory/sessionStorage only; claims `iss/aud/jti/sub/exp/iat/ver` (Pilot currently HS256 with `sub/exp/iat/ver` only).
- Refresh: opaque rotating token, hashed at rest, per-device family, in `HttpOnly; Secure; SameSite=Strict` cookie scoped to the BFF. Main BFF exists and is hardened; Pilot needs new `/api/auth/session` + refresh routes mirroring it.
- Revocation: `revoked_tokens(jti)` denylist + existing `token_version` bump on logout-all / password change / deactivation; refresh-token reuse (replay of rotated token) revokes the family.
- Pilot frontend middleware gates for `/admin,/college,/hr,/pilot,/profile` become possible once the cookie exists (P-SEC-15); until then backend RBAC remains authoritative (verified sampled Dec-13).
- Migration: additive tables (Alembic for Main; Pilot has no `alembic_version` — stamp plan is part of the separate FK/Alembic decision), 7-day dual-accept window, forced one-time re-login at cutover (acceptable for pilot cohorts; bundle with Batch A rotation/deployment window).

**Interim alternative if deferred by owner:** reduce `ACCESS_TOKEN_EXPIRE_MINUTES` 1440 → ≤480 as a signed residual mitigation. Not recommended as the endpoint (still leaves JS-readable durable tokens).

**Decision needed:** owner approval to schedule this architecture batch; TTL-only change also needs explicit approval (user-visible re-logins).

## 4. CSP nonce residual (M-SEC-11 remainder)

Bare `https:` wildcards removed this batch (both CSP sources). `script-src/style-src 'unsafe-inline'` remains because Next hydration requires it without nonces; nonce CSP needs middleware-generated nonces + dynamic layout (loses some static prerendering). **Proposal:** accept as signed residual for the local pilot, or schedule a nonce spike on the isolated clone. Decision needed with §3 (both touch middleware).

## 5. Pilot git initialization gate (P-SEC-23, first half)

**Inspection complete (no repo created):** `D:\Opportunity-Pilot\.git` absent. `.gitignore` hardened this batch (added `scratch/`, `backend/backups/`, `backend/.runtime/`, alternate `.next-*` builds, `*.log`, DB journal/WAL/SHM, `.env.*` with `!.env.example`; `*.db`/`*.env` were already covered). Heavy/private dirs that would be excluded: `scratch/` 132 MB (~18 DB clones, contents unopened), `backend/backups/` 76 MB, frontend builds ≈661 MB total, `node_modules`. Junk files present for owner disposition (not deleted): 0-byte `0`, 0-byte `{r[3]}'`, `powershell.cmd`, `scratch_aud_openapi.json` (423 KB).

**Proposed sequence (separate approval):** 1) fresh verified snapshot (2026-12-13 snapshot exists); 2) `git init`; 3) `git status` review proving no `*.db`/`.env`/`node_modules` staged; 4) secret-pattern scan (gitleaks unavailable — explicit grep pattern list, results reported); 5) first commit; 6) report. Rollback before first commit = delete `.git` (working tree untouched). Risk of deferral: all remediation changes remain recoverable only via snapshots.

**Clone purge/encrypt (P-SEC-23, second half):** owner chooses purge-after-backup vs encrypt-at-rest vs move offline for `scratch/` clones + `backend/backups/`. No files deleted in Batch C.

## 6. Legal-text items (M-SEC-16 remainder · P-SEC-17 retention wording)

Done in code (Batch C): both privacy pages no longer claim backups are erased on deletion (now: primary-DB deletion + backup expiry/rotation, draft pending legal review); Main HR signup captures server-recorded consent (`consent_given` required, persisted with timestamp). Still requires counsel/owner: actual retention periods and backup expiry schedule, Gemini/data-processing wording, and Pilot recruitment-sharing claims vs the currently stubbed HR surface (P-SEC-25: Pilot `hr/*` pages are fallbacks, `recruitmentApi` has no UI caller — recommendation: keep surface parked/removed until the product decides to launch Pilot recruitment with consent + the Batch A ownership fixes).

## 7. Residual risks requiring owner sign-off

| # | Residual | Until |
|---|---|---|
| 1 | JS-readable session tokens (sessionStorage interim); 24 h access TTL; no per-token jti revocation in Pilot | §3 ADR scheduled |
| 2 | CSP `unsafe-inline` (no nonces) | §4 decision |
| 3 | FK orphans (Pilot 657, Main 6) persist in live DBs; FK-ON prevents new ones after restart | §1 Option A/B/C chosen + window |
| 4 | Pilot full suite: 131 pre-existing failures (test-helper/schema drift, sampled unrelated to remediation) | Test-hygiene batch (Batch D tracking) |
| 5 | Python CVE/SAST status NOT TESTED (no scanners installed) | Batch D tooling decision |
| 6 | Batch A live gates: Main key rotation, Pilot Next deployment + restarts | Owner go-ahead (§Gates, Batch A report) |
| 7 | Main live `hr_pending` pool disposition (6 users at audit; new registrations now inactive pending approval) | Owner disposition |
| 8 | DB clones/backups at rest (Pilot `scratch/` + `backend/backups/`; Main `backend/backups/` ≈3.5 GB class) | §5 purge/encrypt decision |
