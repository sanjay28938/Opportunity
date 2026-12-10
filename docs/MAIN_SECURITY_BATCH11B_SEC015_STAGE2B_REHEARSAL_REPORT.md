# OpportunityAI Main — SEC-015 Stage 2B Admin Cleanup Rehearsal Report

**Scope:** Isolated rehearsal of reversible `head_admin` cleanup and `k1` credential assessment (`D:\Opportunity` live DB untouched; zero live admin changes; zero migration `025` executed on Main or Pilot; zero credential mutations)  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  
**Date:** 2026-12-09

---

## 1. Stage A — Deep Verification of All `24` `head_admin` Accounts (Read-Only)

All `54` user-ID / actor / email columns across all `82` SQLite tables and all foreign-key constraints pointing to `users` were audited read-only (`?mode=ro`). No password hashes, tokens, or secrets were accessed or exposed.

| Group | User ID(s) | Email(s) & Display Name | Activity & Relationship Proof | Rehearsal Decision |
|---|---|---|---|---|
| **Preserve (Canonical Primary Admin)** | **`5`** | `admin@opportunityai.com` (`OpportunityAI Head Admin`) | **`78` `audit_logs` rows** spanning `college_create`, `college_admin_create`, `college_admin_reset_password`, `create_domain`, `blueprint_import`, `concept_approve`, `cohort_request_approve`, `milestone_exam_seed`, `export_all_colleges_students_csv`, and `admin_login`; `45` passive `notifications`. | **Strictly PRESERVE** (`is_active=True`, protected by hardcoded guard; rotate password out-of-band before production). |
| **Uncertain — Requires Human Confirmation** | **`11`** | `admin@opportunity.ai` (`OpportunityAI Head Admin`) | Created `2026-11-05` alongside demo cohort (`UIDs 14–19`: `college.admin@opportunity.ai`, `student1..5@opportunity.ai`); holds **`18` `admin_login` audit logs** (`45` notifications). While seeded with a weak dev password (`Admin@123456` in `seed_demo_users.py`), it has active demo/QA login history. | **Excluded by default (`uncertain_demo`)**; deactivate only with explicit human confirmation (`--include-uid 11`) in production. |
| **Confirmed Disposable Test Group B1 (`21` E2E Tuple Admins)** | `22, 25, 28, 31, 35, 39, 53, 58, 62, 66, 70, 74, 78, 82, 86, 90, 94, 98, 102, 106, 110` | `admin_<epoch>@opportunity.ai` (`Platform Head Admin`) | Created `2026-11-18`–`2026-11-22`; **`0` `audit_logs`**, **`0` authored records**; **every single ID sits inside a synthetic 4-user E2E tuple** `(admin_<epoch>@opportunity.ai, student_a_<epoch>@iitb.ac.in, student_b_<epoch>@nitt.ac.in, hr_<epoch>@techcorp.com)` matching `test_recruitment_workflow.py` patterns; only passive system `notifications` (`2`–`44` each). | **Deactivate (`is_active=False` + `token_version += 1`)** via reversible cleanup; zero row deletions. |
| **Confirmed Disposable Test Group B2 (`1` Smoke Admin)** | **`52`** | `admin_1dd8d1@opportunity.internal` (`Head Administrator`) | Created `2026-11-18 15:48:37` directly adjacent to `UID=51` (`hr_rbac_a8ad35@example.com`); `1` `admin_login` audit log only, `0` authored records, `.internal` disposable suffix. | **Deactivate (`is_active=False` + `token_version += 1`)** via reversible cleanup; fully restorable if needed. |

*(Safety check: Zero `board_ideas`, `colleges`, `domains`, `test_sets`, `companies`, `recruitment_requests`, or `project_reviews` are owned by any of the `22` Group B accounts.)*

---

## 2. Stage B — Isolated Clone Cleanup & Rollback Rehearsal

### 2.1 Artifact & Script Created
- Created reversible CLI tool [`backend/scripts/cleanup_sec015_admin_sprawl.py`](file:///D:/Opportunity/backend/scripts/cleanup_sec015_admin_sprawl.py):
  - Defaults to **`--dry-run`** (zero writes).
  - Never hard-deletes `users` rows (`is_active=False` only).
  - Refuses to target canonical primary admin `id=5` or leave `< 1` active `head_admin`.
  - Fails closed if `user_token_states` (Alembic migration `025`) is absent unless `--allow-pre-025` is passed.
  - Increments `user_token_states.token_version` atomically via `invalidate_user_tokens()`, records an `AuditLog` entry (`sec015_admin_sprawl_deactivate` / `sec015_admin_sprawl_rollback`), and emits a reversible JSON manifest containing zero secrets.
- Added automated unit/integration test [`backend/tests/test_security_batch11b_sec015_stage2b.py`](file:///D:/Opportunity/backend/tests/test_security_batch11b_sec015_stage2b.py) (`tmp_path` isolated DB).

### 2.2 Isolated Clone Rehearsal Results (`sec015_stage2b_rehearsal.db` in Scratch Directory)
Cloned `D:\Opportunity\backend\opportunity.db` (`88,674,304` bytes) using SQLite's read-only `.backup()` API into `scratch\sec015_stage2b_rehearsal.db` and executed the full lifecycle strictly against the clone:

1. **Pre-025 Discovery & Fail-Closed Guard:**
   - Confirmed clone started at `alembic_version == [('022_add_profile_degree_duration_and_semester',)]`, **yet** tables from `023` (`concept_understanding_records`) and `024` (`project_credentials`) were already present while `025` (`user_token_states`, `revoked_tokens`) were absent (`False`).
   - Direct `alembic upgrade head` from `022` exited `1` (`table already exists`); running `alembic stamp 024_practical_projects_and_student_portfolio` (`exit 0`) followed by `alembic upgrade head` (`exit 0`) upgraded cleanly to `025_auth_token_revocation`!
   - Running `apply_cleanup(..., require_migration_025=True)` prior to `025` aborted safely (`RuntimeError`, `0` DB mutations).
   - Running `--dry-run` classified `24` total -> **`22` confirmed targets**, **`1` preserved (`id=5`)**, **`1` uncertain human review (`id=11`)**, `remaining_active_after_apply=2`.
2. **After `--apply` on Clone (Post-025):**
   - Deactivated exact `22` IDs (`22, 25, 28, 31, 35, 39, 52, 53, 58, 62, 66, 70, 74, 78, 82, 86, 90, 94, 98, 102, 106, 110`) with `token_version` incremented from `1` -> `2`.
   - Total `users` unchanged (`113`); active `head_admin`: **`2`** (`id=5`, `id=11`), inactive `head_admin`: **`22`**; `project_credentials`: **`18`**.
   - **Pre-cleanup JWT checks (`GET /auth/me` via FastAPI `TestClient` wired to clone):**
     - Before cleanup: `uid5=200`, `uid11=200`, `uid22=200`, `uid52=200`.
     - After `--apply`: `uid5=200`, `uid11=200`, **`uid22=401`**, **`uid52=401`**.
   - `PRAGMA integrity_check` = **`[('ok',)]`**. (`PRAGMA foreign_key_check` showed only `6` pre-existing unrelated orphaned `task_hints` rows `1679..1684` referencing missing `day_tasks`; zero FK errors on `users`, `audit_logs`, `notifications`, or `project_credentials`.)
3. **After `--rollback` on Clone:**
   - Restored all `22` accounts cleanly (`ha_active=24`, `ha_inactive=0`, `users_total=113`, `creds_count=18`).
   - Previously invalidated JWTs for `uid22` and `uid52` returned **`200 OK`** again cleanly (`POST_ROLLBACK_AUTH_ME: uid5=200 uid11=200 uid22=200 uid52=200`).
   - `PRAGMA integrity_check` = **`[('ok',)]`**.

### 2.3 SEC-015 Pytest Verification
- **Command:** `Set-Location 'D:\Opportunity\backend'; d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch11_sec015_stage1.py tests/test_security_batch11a_sec015_stage2a.py tests/test_security_batch11b_sec015_stage2b.py -vv -rs`
- **Result:** **`20 passed, 0 failed, 0 skipped`** (`1` Starlette `httpx2` deprecation warning) in `10.97s`.

---

## 3. Stage C — Recommendation for the `18` Synthetic `k1` Credential Records

Read-only inspection of all `18` `project_credentials` rows (`urn:uuid:cred-alice-1795011080` through `1795381183`) and cross-table references confirmed:
- All `18` records correspond to paired `student_a_<epoch>@iitb.ac.in` test rows (`sp_id=1..18`), carry synthetic placeholder `hmac_signature='sig_alice_proof_123'` (`canonical_payload='{}'`, `expires_at == issued_at`, `0` `project_credential_events`).
- **Active external references exist:** **`14`** `student_recruitment_preparations.tailored_resume` JSON blobs embed `urn:uuid:cred-alice-<epoch>`, and **`21`** `shortlist_candidates` rows link those `18` student accounts (`FK project_credential_events -> RESTRICT`).
- **Recommendation:** **Cleanup/deletion is NOT necessary and NOT recommended on `opportunity.db`.** Leaving the `18` synthetic rows untouched preserves recruitment prep & shortlist referential consistency while Stage 2A's `_is_valid_hex_sha256_signature()` + strict `key_id` keyring already guarantees `GET /portfolio/verify/{id}` and `verify_project_credential()` fail closed (`HMAC_SIGNATURE_MISMATCH`, `is_valid=False`). Only on a fresh clean production DB build should test fixtures be excluded from initial seeding.

---

## 4. Remaining Deployment Dependencies (Required Before Live Stage 2B Execution)

1. **Explicit Operator Approval & Cold Backup:** Live `opportunity.db` remains untouched until explicit maintenance approval + pre-change backup copy.
2. **Alembic Stamp + Upgrade Sequence:** Because `023` and `024` tables already exist in `opportunity.db` (`alembic_version == 022`), approved maintenance must run `alembic stamp 024_practical_projects_and_student_portfolio` followed by `alembic upgrade head` (`025_auth_token_revocation`) prior to `cleanup_sec015_admin_sprawl.py --apply`.
3. **Human Confirmation on `UID=11` (`admin@opportunity.ai`):** Decide whether to include `--include-uid 11` during live cleanup or retain + rotate its password out-of-band alongside `UID=5` (`admin@opportunityai.com`).
4. **Live Main Application Restart Window:** Running backend (`8000`) / frontend (`3000`) were untouched and will require restart after migration `025` so new code + `user_token_states` apply together cleanly.

---

## 5. Live DB, Git, Flags & Pilot Integrity Confirmation

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes (unchanged)
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** (unchanged)
  - `PRAGMA integrity_check`: **`[('ok',)]`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`** (`025` not applied to live DB)
  - Active `head_admin` count: **`24`** (unmodified); `project_credentials` count: **`18`** (unmodified)
- **Git State:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (`265` modified/untracked entries: pre-existing files preserved; zero Git resets/commits).
- **Flags, Live Ports & Pilot Isolation:** `ENVIRONMENT=development`, `AI_MOCK_MODE=True`, `ALLOW_UNSAFE_HOST_EXECUTION=False`; live ports `8000: True`, `3000: True`, `8001: True`, `3001: True`; Pilot DB untouched ([pilot_live.db](file:///D:/Opportunity-Pilot/backend/pilot_live.db) `8,290,304` bytes, `LastWriteTime` `08-12-2026 14:51:59`).

**Stopped cleanly without modifying live databases, deactivating live admins, or altering stored credentials. Awaiting explicit approval before any live DB maintenance or Stage 2B execution.**
