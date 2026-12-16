# OpportunityAI Main — Master Security Remediation Report (2026-12-13)

**Scope:** `D:\Opportunity` (OpportunityAI Main) — Batches A–J execution covering code fixes, clone verification, dependency & SAST scanning, regression coverage, and release-readiness gating.  
**Pilot Isolation Boundary:** `D:\Opportunity-Pilot` (`pilot_live.db`, ports `8001`/`3001`) was **not touched** from this `D:\Opportunity` session in compliance with workspace isolation rules (`AGENTS.md` Rule 4). Pilot batches (D2, D3 Pilot FK, D7 Pilot Git init, D11 Pilot HR surface, D13 Pilot project grading, Pilot D5/D6/D14/D15) must be executed from a separate session opened on `D:\Opportunity-Pilot`.

---

## 1. Baseline & Integrity Invariants (Verified Before & After)

| Item | Evidence |
|---|---|
| Live Main DB | `backend/opportunity.db` — `100,335,616` B, SHA-256 `a1d688c4d21b99ae5b4f758bbbaee7fefdfc61c7c5f59bda12567f60db4ef1f9` (**unchanged before and after all tests/scans**) |
| Live DB Integrity | `PRAGMA integrity_check = ('ok',)` |
| Live Alembic Head | `026_agent_system` (migration `027_batch_f_refresh_and_reset_tokens` written & clone-verified; live migration **gated**) |
| Live FK Violations | `6` rows in `task_hints` (`id` `1679..1684`, `task_id` `732, 733`); clone-verified repair reduces violations to `0` (live repair **gated**) |
| Master Backup | `backend/backups/security-remediation-master-2026-12-13/` (`opportunity_pre_master.db`, `main_working_tree.patch`, `main_git_status.txt`, `source_pre/`, `main.env.pre`) |
| Safety Invariants | `AI_MOCK_MODE=true` preserved; `ALLOW_UNSAFE_HOST_EXECUTION=false` preserved; Git history untouched; zero secrets printed; no live restart or deployment executed |

---

## 2. Batch Execution Summary (Main `D:\Opportunity`)

### Batch E — Critical & Key Rotation Preparation (D1 / M-SEC-01)
- **Code Status:** `backend/app/config.py` removes public fallback defaults (`SECRET_KEY`, `CREDENTIAL_SIGNING_KEY` default `""`) and fails fast when missing/weak/default/shared outside `TEST_ENVIRONMENTS`.
- **Rotation Tool:** `backend/scripts/rotate_main_signing_keys.py` implemented & verified (`test_security_remediation_batchE.py` — 2/2 passed). Dry-run prints only key presence; `--apply` backs up `.env`, generates distinct 64-byte URL-safe keys, preserves previous credential key verify-only in `CREDENTIAL_SIGNING_KEYS`, validates `Settings` in an isolated subprocess, and never prints secret values.
- **Live Gate:** Live `backend/.env` still holds pre-rotation keys and `ACCESS_TOKEN_EXPIRE_MINUTES=1440`; live backend (`PID 22348` on `:8000`) has **not** been restarted.

### Batch F — Authentication, Authorization & Completion Integrity (D4, D5, D12)
- **D4 (`M-SEC-03` Completion Semantics):**
  - `backend/app/services/curriculum_service.py` + `app/api/curriculum.py`: `complete_concept_for_student` enforces server-recorded passing quick-check evidence (`409 Conflict` when missing) while permitting concepts with zero quick checks to be marked reviewed; `submit_task_attempt` sets `is_submitted=True`, `self_check_passed=False`, and withholds `reference_solution` until graded pass (or guided spreadsheet task); `save_student_reflection` records reflection only and derives `StudentDayProgress.status` from completed concepts + submitted task attempts without downgrading historical completed rows.
  - `backend/app/services/adaptive_learning_service.py` + `app/schemas/adaptive.py`: ignores client-supplied `latest_score` and computes tier adjustments strictly from `UnderstandingAttemptHistory`.
  - `backend/app/services/activity_service.py`: checks server `_step_completion_evidence` before marking `PlanStep.is_done=True` and only syncs curriculum when `step.is_done` is true.
- **D5 (`M-SEC-08` / `M-SEC-19` Session Architecture):**
  - Backend: `RefreshToken` (`backend/app/models/auth_security.py`), Alembic migration `027_batch_f_refresh_and_reset_tokens.py`, `ACCESS_TOKEN_EXPIRE_MINUTES = 15` default in `config.py`, `POST /auth/refresh` rotating refresh tokens with replay-detection family revocation, `POST /auth/logout` revoking `jti` + refresh family (or all families on `all_sessions=True`), and `invalidate_user_tokens` revoking all refresh families.
  - Frontend: `frontend/src/app/api/auth/session/route.ts` stores `REFRESH_COOKIE_NAME` (`opportunity_ai_refresh`) as `HttpOnly; SameSite=Strict; Secure` (prod/HTTPS) scoped to `path=/api/auth/session`, implements `PUT /api/auth/session` (`x-session-refresh: 1` + same-origin CSRF guard) to rotate refresh tokens server-side, and updates `DELETE /api/auth/session` to forward the HttpOnly refresh token to backend `/auth/logout` before clearing cookies. `frontend/src/lib/auth.ts` + `lib/api.ts` provide single-flight deduplicated silent 401 refresh + retry once, and `login`, `signup`, and `change-password` pass `refresh_token` to `syncServerSession`.
- **D12 (Password Reset):**
  - `PasswordResetToken` (SHA-256 hashed at rest), `POST /auth/password-reset/request` (enumeration-safe identical `200` response, IP+email throttled, 3/hour cap, `PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV=False` default), and `POST /auth/password-reset/confirm` (single-use, 30-min expiry, policy-enforced, bumps `token_version` & revokes all refresh families). No real emails sent.

### Batch G — Database Integrity & Data Protection (D3, D8, D9)
- **D3 (`task_hints` 6 Orphans + Alembic `027`):**
  - Rehearsed on isolated SQLite clone `%TEMP%\opp_batch_g_clone.db`: deleting the 6 orphan rows (`task_hints.id` `1679..1684`, `task_id` `732, 733`) reduced `task_hints` `5307 -> 5301`, `PRAGMA foreign_key_check` `6 -> 0`, `PRAGMA integrity_check = ('ok',)`.
  - Rehearsed Alembic `026_agent_system -> 027_batch_f_refresh_and_reset_tokens -> 026_agent_system -> 027_batch_f_refresh_and_reset_tokens`: exited `0`.
  - Live DB left untouched pending explicit D3 approval.
- **D8 (Backups Inventory):** Classified `backend/backups/` (~3.5+ GB across 41 historical phase2a/2b/sec-batch DB snapshots, `legacy_venv_archive.zip`, and `security-remediation-*` baselines); zero files deleted pending approval.
- **D9 (Privacy & Legal Text):** Privacy page updated in code (Batch C) to reflect primary-DB deletion and backup retention reality; formal retention periods & legal wording remain pending counsel sign-off.

### Batch H — Application Hardening & CSP Nonces (D6 / M-SEC-11)
- **D6 (`M-SEC-11` Per-Request CSP Nonces):**
  - `frontend/src/middleware.ts` generates a 16-byte cryptographic nonce per request (`globalThis.crypto.getRandomValues`), forwards `x-nonce` and `Content-Security-Policy` to SSR, and sets `script-src 'self' 'nonce-<val>' 'strict-dynamic'` in production with zero `'unsafe-inline'` and zero `'unsafe-eval'`.
  - `frontend/src/app/layout.tsx` reads `await headers()` (`x-nonce`) so Next.js 16 opts into dynamic per-request rendering and attaches matching nonces to all rendered `<script>` tags.
  - `frontend/next.config.mjs` removes `'unsafe-inline'` from production `script-src`.
  - Live `next start` smoke verification on `:3017`: HTTP `200`, `X-Powered-By` absent, distinct nonces per request, `13/13` `<script>` tags nonced matching the CSP response header, `0` unnonced inline scripts. (`style-src 'self' 'unsafe-inline'` retained and documented for dynamic React inline `style={{ width }}` progress/visualizer attributes.)

### Batch I — Product Integrity, Scanning & Assurance Backlog (D10, D14, D15, PSEC-010/020 parity)
- **PSEC-010 / PSEC-020 / Bandit B103:**
  - `auto_grader_service.py`: empty stdout with `expected_output=None` no longer auto-passes (`passed=False`, `score=0.0`).
  - `domain_builder_service.py`: `_is_formula_leading` and `find_formula_leading_titles` reject leading `=`, `+`, `-`, `@` in blueprint CSV/import titles.
  - `code_runner_service.py`: temp directory/source modes tightened from `0o777`/`0o666` to `0o700`/`0o600` with host uid/gid execution.
- **D10 (`hr_pending` 6 Live Accounts):** Read-only inspection confirmed all 6 (`id` `43, 44, 45, 47, 49, 50`, created `2026-11-18`, `is_active=1`, `companies_by_hr=[]`) are legacy test accounts (`test_hr_*@example.com`, `hr_rbac_*@example.com`, `hr_http_*@techcorp.example.com`). Left untouched pending owner disposition.
- **D14 (Python CVE, SAST & Secret Scan):**
  - `pip-audit 2.10.1` in isolated `%TEMP%\opp-sec-tools` venv against `backend/requirements.lock.txt` (51 pinned packages): **0 known vulnerabilities**.
  - `bandit 1.9.4` on `backend/app` (60,743 lines): **0 High**, **12 Medium** (verified false positives: 2 loopback-validated Ollama `urlopen`, 4 container `/tmp` mount/temp-root allowlist checks, 6 static educational SQL strings), **54 Low** (0 `B103`).
  - `npm audit` on `frontend`: **0 vulnerabilities**.
  - Source secret-pattern scan (`AIzaSy`, `sk-*`, private keys, `ghp_*`): **0 hits**.
  - `.github/workflows/security.yml` updated to pin `pip-audit==2.10.1` and include Batch E/F/I/1A/9/9A suites.
- **D15 (Drifted Test Hygiene):** Fixed `test_security_batch1a.py` (deprecated `/api/recruitment` now `404`), `test_security_batch9_sec014.py` (added required `consent_given=True`), and `test_security_batch9a_sec014a.py` (asserts test throttle isolation without false-failing when a live server owns `.runtime/auth_throttle.db`).

---

## 3. Approval Gates Required Before Live Execution

1. **D1 + D5 Live Rotation & Service Restart Window (Critical/High):**
   - **Action:** Run `python scripts/rotate_main_signing_keys.py --apply`, set `ACCESS_TOKEN_EXPIRE_MINUTES=15` and explicit `ENVIRONMENT` in `backend/.env`, rebuild/restart Main backend (`:8000`) and frontend (`:3000`).
   - **Impact:** Forces one-time re-login for all active Main users; activates all Batch A–I backend & frontend controls.
   - **Rollback:** Restore `.env.pre-rotation-*` and `backend/backups/security-remediation-master-2026-12-13/source_pre` and restart services.
2. **D3 Live DB Orphan Repair & Alembic Migration `027` (High/Medium):**
   - **Action:** Take fresh pre-window DB backup, run `DELETE FROM task_hints WHERE task_id NOT IN (SELECT id FROM day_tasks)` (removes 6 orphan rows `1679..1684`), run `alembic upgrade head` (`026 -> 027`).
   - **Impact:** Adds `refresh_tokens` + `password_reset_tokens` tables and removes 6 unreachable orphan hints.
   - **Rollback:** Stop backend, restore pre-window DB backup file (or `alembic downgrade 026_agent_system`).
3. **D10 Live `hr_pending` Pool Disposition (Low/Medium):**
   - **Action:** Approve deactivating (`is_active=False`) or purging the 6 legacy `2026-11-18` `hr_pending` test accounts (`id` `43, 44, 45, 47, 49, 50`).
   - **Rollback:** Restore `is_active=1` flags or DB backup.
4. **D8 Backup Disposition & D9 Counsel Legal Sign-off:**
   - **Action:** Approve retention/encryption/purge policy for the 41 historical `opportunity_backup_phase2*.db` files (~3.5 GB) and counsel approval of retention periods in `/privacy`.
5. **Pilot Remediation (`D:\Opportunity-Pilot`):**
   - **Action:** Open a dedicated session in `D:\Opportunity-Pilot` to execute Pilot's D2, D3, D5, D6, D7, D8, D9, D11, D12, D13, D14, D15 actions without violating Main/Pilot workspace isolation.
