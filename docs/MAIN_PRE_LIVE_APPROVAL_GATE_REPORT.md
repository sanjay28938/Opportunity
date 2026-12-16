# OpportunityAI Main — Pre-Live Approval Gate Verification Report (2026-12-13)

**Scope:** Exclusively `D:\Opportunity` (Main). Strictly read-only verification — zero code, configuration, database, credential, backup, Git history, or running-service modifications performed.  
**Pilot Isolation:** `D:\Opportunity-Pilot` (`pilot_live.db`, ports `8001`/`3001`) was not accessed or modified.

---

## Gate Summary Matrix

| Gate | Scope | Current Status | Blocking Risk | Owner Decision Required |
|---|---|---|---|---|
| **G1 (D1 + D5 + D6)** | Live `.env` key rotation (`SECRET_KEY`, `CREDENTIAL_SIGNING_KEY`), `ENVIRONMENT`, `ACCESS_TOKEN_EXPIRE_MINUTES=15`, backend `:8000` & rebuilt frontend `:3000` restart | **Code & Build Ready; Live NOT Applied** | Live `:8000` still runs pre-fix code with public default signing keys (`len=47`, `CREDENTIAL_SIGNING_KEY` absent in `.env`) and `1440`-min token TTL; live `:3000` runs `next dev` bound to `::`. | Approve rotation window + running `rotate_main_signing_keys.py --apply` + `.env` updates + service restarts. |
| **G2 (D3 + Alembic 027)** | Delete 6 orphan `task_hints` rows (`1679..1684`) + run `alembic upgrade head` (`026 -> 027`) | **Clone-Verified; Live NOT Applied** | Live DB lacks `refresh_tokens` / `password_reset_tokens` tables and carries 6 FK violations preventing clean FK enforcement. | Approve D3 Option A deletion (6 orphan hints) and live Alembic `027` upgrade post-backup. |
| **G3 (D10)** | Disposition of 6 live `hr_pending` users (`43, 44, 45, 47, 49, 50`) | **Reconfirmed; Unchanged** | 6 legacy `2026-11-18` synthetic test HR accounts remain `is_active=1`. | Approve deactivating (`is_active=0`) or deleting these 6 synthetic test accounts (and `hr_access_requests` `4..9`). |
| **G4 (D8)** | Retention, encryption, and cleanup of `backend/backups/` (`3.654 GB`, 766 files) & `.runtime/` snapshots | **Inventoried; Unchanged** | Plaintext SQLite DB copies containing bcrypt hashes and user PII sit unencrypted on disk with inherited ACLs. | Approve encrypted archival/retention policy and purge of redundant `phase2a` / `.runtime` clones after G1–G2 soak. |
| **G5 (D9 + D12)** | `/privacy` legal text accuracy, retention periods, and password-reset email readiness | **Code/Text Gaps Documented; Counsel Pending** | `/privacy` still has draft banner, omits HR PII, references Gemini API while `AI_MOCK_MODE=true`, lacks concrete retention periods; D12 lacks SMTP delivery & UI pages. | Approve counsel legal review + confirm admin-mediated reset vs authorizing SMTP/email provider. |

---

## Detailed Gate Verification

### Gate G1 — D1 Key Rotation, D5 TTL/Session Activation & D6 CSP Nonce Cutover
- **Evidence:**
  - Live `backend/.env` inspection (boolean/length only): `ENVIRONMENT` is **ABSENT**; `SECRET_KEY` is **PRESENT (len=47)**; `CREDENTIAL_SIGNING_KEY` is **ABSENT**; `CREDENTIAL_SIGNING_KEY_ID` is **ABSENT**; `ACCESS_TOKEN_EXPIRE_MINUTES=1440`; `AI_MOCK_MODE=true`; `ALLOW_UNSAFE_HOST_EXECUTION=False`; `ALLOWED_ORIGINS=http://localhost:3000,http://127.0.0.1:3000`.
  - Live processes: `:8000` (`PID 22348`, started `2026-12-13 01:17:45`) runs pre-Batch A–I code; `:3000` (`PID 26480`) runs Next dev server on `::`.
  - `backend/scripts/rotate_main_signing_keys.py` tested on temp `.env` (`test_security_remediation_batchE.py`: 2/2 passed).
  - Rebuilt `frontend/.next` (`BUILD_ID: EXdQqOtBKgJWE0FVO_Bb-`) verified on `:3017` (`13/13` `<script>` tags carry matching per-request CSP nonces, `0` unnonced inline scripts, `X-Powered-By` absent).
- **Risks:**
  - Restarting `:8000` without rotating `.env` first will fail fast by design (`config.py` rejects known defaults/empty secrets).
  - Note on `rotate_main_signing_keys.py`: because `CREDENTIAL_SIGNING_KEY` is currently absent from `backend/.env`, `--apply` performs a **hard cut** (`k2026_cred_v3`) unless the operator manually places the legacy key in `CREDENTIAL_SIGNING_KEYS` as verify-only `{"k1": ...}` for the 18 already-expired `project_credentials` rows (see `SECURITY_REMEDIATION_OWNER_DECISION_REVIEW.md` §3 D1 Option R1).
  - All active users will be forced to log in once after rotation.
- **Required Owner Decision:** Approve G1 cutover window, confirm R1 credential key-ring handling (`k1` verify-only vs hard cut since all 18 credentials are expired), and choose target `ENVIRONMENT` (`production` vs `staging` vs `development` with `ACCESS_TOKEN_EXPIRE_MINUTES=15`).
- **Exact Proposed Next Action:**
  1. Take fresh pre-cutover backups of `backend/.env` and `backend/opportunity.db`.
  2. Run `python scripts/rotate_main_signing_keys.py --apply` (and if R1 verify-only is chosen, set `CREDENTIAL_SIGNING_KEYS` per console runbook), set `ACCESS_TOKEN_EXPIRE_MINUTES=15` and explicit `ENVIRONMENT`.
  3. Apply G2 (Alembic `027`) while `:8000` is stopped, then restart `:8000` and start `:3000` (`npm run start -- -H 127.0.0.1 -p 3000`) and run post-cutover API/browser smoke tests.

### Gate G2 — D3 Orphan `task_hints` Repair (6 Rows) & Alembic `027` Migration
- **Evidence:**
  - Live `opportunity.db` has `alembic_version = 026_agent_system`, `refresh_tokens` absent, `password_reset_tokens` absent, and **exactly 6 FK violations**: `task_hints.id` `1679, 1680, 1681` (`task_id=732`, hint levels 1–3, Python conditional validation hints) and `1682, 1683, 1684` (`task_id=733`, hint levels 1–3, list-comprehension average hints).
  - Parent `day_tasks` has `id=731` (`day_id=728`, `d1_w26d7_task`) and resumes at `id=1824` (`day_id=729`, `d5_w1d1_task`); IDs `732` and `733` do not exist. Zero tables have foreign keys referencing `task_hints`.
  - Clone dry-run (`%TEMP%\opp_batch_g_clone.db`): `DELETE FROM task_hints WHERE task_id NOT IN (SELECT id FROM day_tasks)` removed exactly 6 rows (`5307 -> 5301`), `PRAGMA foreign_key_check` dropped `6 -> 0`, `PRAGMA integrity_check = ('ok',)`. Alembic `upgrade head` (`026 -> 027`), `downgrade 026_agent_system`, and re-`upgrade head` all exited `0`.
- **Risks:** Deletion of the 6 orphan rows is irreversible except via restoring the pre-window DB backup; keeping them causes `PRAGMA foreign_key_check` failures whenever FK enforcement is checked.
- **Required Owner Decision:** Approve D3 Option A (delete the 6 unreachable orphan `task_hints` rows) and approve running `alembic upgrade head` (`027_batch_f_refresh_and_reset_tokens`) on live `opportunity.db`.
- **Exact Proposed Next Action:** With `:8000` stopped and a verified pre-window backup created, execute the 6-row `DELETE` in one transaction, verify `PRAGMA foreign_key_check = 0`, run `alembic upgrade head`, and verify `refresh_tokens` + `password_reset_tokens` + `integrity_check = ok`.

### Gate G3 — D10 `hr_pending` 6 Live Accounts Disposition
- **Evidence:**
  - Read-only query across all 95 tables confirms the 6 `hr_pending` rows in `users` (`id` `43, 44, 45, 47, 49, 50`) are all synthetic test accounts created `2026-11-18` (`test_hr_157ebb@example.com`, `test_hr_62d0ae@example.com`, `test_hr_40b0a8@example.com`, `hr_http_ac3dc1@techcorp.example.com`, `hr_rbac_ea33a8@example.com`, `hr_rbac_88834d@example.com`), all with `is_active=1`, `college_id=None`, `consent_given=0`.
  - Only child rows across the entire DB are their 6 corresponding `hr_access_requests` rows (`id` `4..9`, `status='pending'`, `reviewed_by_admin_id=None`). Zero `companies`, `recruitment_requests`, `audit_logs`, `plans`, or `profiles` exist for them.
- **Risks:** Leaving `is_active=1` allows synthetic pre-approval HR accounts to authenticate until rotated/deactivated; deleting without approval would violate R7/D10 policy.
- **Required Owner Decision:** Choose between (A) setting `is_active=0` (reversible deactivation) or (B) deleting the 6 synthetic `2026-11-18` test rows + their 6 `hr_access_requests` rows.
- **Exact Proposed Next Action:** After owner choice and pre-window backup, apply the single-transaction update/delete and record row-level before/after audit proof.

### Gate G4 — D8 Backups & `.runtime/` At-Rest Disposition
- **Evidence:**
  - `backend/backups/` contains **766 files totaling 3,741.31 MB (3.654 GB)**:
    - 38 `opportunity_backup_phase2a_*.db` snapshots (`3,180.02 MB`, Nov 20–22, 2026)
    - 1 `opportunity_backup_phase2b_20261122_235424.db` (`84.18 MB`)
    - 2 `opportunity_pre_*.db` snapshots (`169.13 MB`, Dec 8–9, 2026)
    - `legacy_venv_archive.zip` (`99.80 MB`)
    - `security-remediation-2026-12-13/` (`359` files, `103.91 MB`)
    - `security-remediation-master-2026-12-13/` (`361` files, `104.28 MB`)
  - Additionally, `backend/.runtime/` holds numerous R1–R9 working `.db` clones and pre-seed snapshots (`opportunity_pre_r*.db`, `r*_clone.db`, `audit_clone.db`).
  - All are unencrypted SQLite files containing user emails and bcrypt password hashes, stored inside the workspace tree with standard user ACLs.
- **Risks:** Plaintext backups increase data-at-rest breach blast radius if the host filesystem is read; premature deletion before G1/G2 soak removes rollback safety.
- **Required Owner Decision:** Approve retaining only encrypted/ACL-restricted rollback baselines (`security-remediation-master-2026-12-13/` + fresh post-cutover backup) and purging or archiving offline the 39 Nov-2026 phase2a/2b snapshots and `.runtime/r*_clone.db` workfiles after G1–G2 soak passes.
- **Exact Proposed Next Action:** Generate a SHA-256 manifest, move/encrypt retained snapshots to an access-restricted location outside the repo tree, verify restore on a test read, then purge approved redundant copies.

### Gate G5 — D9 Legal/Privacy Wording & D12 Email Delivery Readiness
- **Evidence:**
  - [privacy/page.tsx](file:///d:/Opportunity/frontend/src/app/privacy/page.tsx) carries an *"MVP Legal Notice (Draft Policy)"* banner (`October 2026`), states primary-DB deletion + backup expiry (*"retention periods pending legal review"*), omits HR registrant PII collected on `/signup`, and still states *"Google Gemini API processes your academic profile data"* despite Main operating in `AI_MOCK_MODE=true` (zero paid external AI).
  - [settings/page.tsx](file:///d:/Opportunity/frontend/src/app/settings/page.tsx) implements account deletion (`ConfirmModal` with typed `"DELETE"` -> `DELETE /auth/me` -> `clearSession()`), without password re-authentication on Main (unlike Pilot) and without a personal data export endpoint.
  - D12 password reset backend token endpoints exist, but **zero SMTP/email integration** and **zero `/forgot-password` / `/reset-password` frontend UI pages** exist (`PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV=False` default).
- **Risks:** Incomplete privacy disclosures (missing HR PII, unapproved retention windows, Gemini wording vs mock mode) and unusable self-service password reset in production without an email provider.
- **Required Owner Decision:** (1) Counsel sign-off on actual retention windows, audit-log retention, HR PII disclosure, and AI processing disclosure; (2) Confirm admin-mediated reset policy for launch OR authorize building an SMTP/email integration + `/forgot-password` UI.
- **Exact Proposed Next Action:** Submit [privacy/page.tsx](file:///d:/Opportunity/frontend/src/app/privacy/page.tsx) and D8 retention schedule for legal review; keep `PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV=False` until an approved email provider is configured.

---

## Items 9 & 10 — Curriculum Test Investigation, Scans, Build & Git Status

- **Item 9 (`test_phase2a_curriculum.py` 2 failures):** `backend/scripts/phase2a_curriculum_seeder.py` hardcodes `BASELINE_EXPECTATIONS["quick_check_questions"] = 8842` (Nov-2026 pre-R2 count). Subsequent Dec-13 R2 curriculum remediation legitimately seeded additional questions to `12,836`. Both failing tests clone live `opportunity.db` and fail in `verify_table_counts()` before exercising migration logic (`test_concept_ownership_safeguard_prevents_silent_cross_day_moves` never reaches its ownership assertion). **Recommendation:** Isolate these historical Nov-2026 seeder tests to a dedicated minimal/archived fixture DB or retire them from live-DB-dependent runs rather than altering `BASELINE_EXPECTATIONS` on the historical seeder.
- **Item 10 (Current Verified Test, Scan, Build & Git State):**
  - **Backend Security Suites:** `347 passed, 0 failed` (29 security/auth/adaptive/compliance/sandbox suites, in-memory DB).
  - **Frontend Security Suites:** `16 passed, 0 failed` (`sec010.test.mjs` + `sec013.test.mjs`).
  - **Type-Check & Build:** `npx tsc --noEmit` (0 errors); `npm run build` (`next build` 16.5.1, exit 0, `BUILD_ID: EXdQqOtBKgJWE0FVO_Bb-`); `:3017` prod CSP nonce probe verified (`13/13` nonced scripts, `0` `unsafe-inline` in `script-src`).
  - **Scanners (D14):** `pip-audit 2.10.1` (`51` pins): `0` CVEs; `bandit 1.9.4` (`60,743` LOC): `0` High / `12` verified-FP Medium / `54` Low; `npm audit`: `0` vulns; secret scan: `0` hits.
  - **Git (`D:\Opportunity`):** Branch `integration/phase1-phase2-mastery` @ `af316cf7` (`218` dirty entries: `118` modified, `100` untracked — includes prior phase work plus Batches A–J security code/tests/docs; history untouched).
