# OpportunityAI Main — SEC-015 Remediation Report (Batch 1: Investigation, Design & Non-Invasive Baseline)

**Scope:** `D:\Opportunity` (SEC-015 Batch 1 — non-DB-mutating investigation, compatibility architecture, baseline contract tests, and Stage 2 implementation plan; zero live admin mutations, zero key/credential changes, zero duplicate route removals, zero migration `025` execution)  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  
**Date:** 2026-12-09

---

## 1. Stage A — Privileged Account Investigation & Hardening Design

### 1.1 Read-Only Classification of All `24` Active `head_admin` Accounts (`opportunity.db`)
All `24` rows have `role='head_admin'`, `is_active=1`, `must_change_password=0`, and `consent_given=1` (inspected strictly via `sqlite3 ?mode=ro`; no password hashes, tokens, or secrets read or logged):

| Category | User ID(s) | Email Pattern & Full Name | Created Timestamp(s) | Observed DB Activity (`43` user-ref columns scanned) | Recommended Stage 2 Action *(DB Approval Required)* |
|---|---|---|---|---|---|
| **A1 — Canonical / Primary Seeded Admin** | `5` | `admin@opportunityai.com` (`OpportunityAI Head Admin`) | `2026-10-28 20:28:56` | `audit_logs.actor_user_id: 78`, `notifications.user_id: 45` | **Retain** as primary admin (rotate password out-of-band + enforce `must_change_password=True` if previously default-seeded). |
| **A2 — Seeded Demo Head Admin (`seed_demo_users.py`)** | `11` | `admin@opportunity.ai` (`OpportunityAI Head Admin`) | `2026-11-05 14:16:00` | `audit_logs.actor_user_id: 18`, `notifications.user_id: 45` | **Deactivate** (`is_active=0` + `invalidate_user_tokens()`) in staging/prod; retain only if non-prod demo workflow requires it after password rotation. |
| **A3 — Automated Smoke / Acceptance Test Admin** | `52` | `admin_1dd8d1@opportunity.internal` (`Head Administrator`) | `2026-11-18 15:48:37` | `audit_logs.actor_user_id: 1`, `notifications.user_id: 32` | **Deactivate** (`is_active=0` + `invalidate_user_tokens()`), preserving `audit_logs` foreign/audit history. |
| **A4 — Ephemeral E2E Test Harness Accounts (`21` rows)** | `22, 25, 28, 31, 35, 39, 53, 58, 62, 66, 70, 74, 78, 82, 86, 90, 94, 98, 102, 106, 110` | `admin_<epoch>@opportunity.ai` (`Platform Head Admin`) | `2026-11-18 13:56` – `2026-11-22 20:59` | **`0` audit logs**, **`0` created domains/colleges/plans/reviews/requests** (only passive system `notifications`: `2`–`44` each) | **Deactivate** all `21` rows (`is_active=0` + `invalidate_user_tokens()`) via an approved maintenance script (never hard-delete rows referenced by FK logs). |

*(Note: Epoch suffixes on `18` of those A4 accounts match the exact timestamps of `project_credentials` `urn:uuid:cred-alice-<epoch>`, confirming they originated from Nov 18–22 automated E2E capstone/recruitment test runs.)*

### 1.2 Every Fallback Credential & Admin Seeding Path Identified
1. [`backend/scripts/seed_head_admin.py`](file:///D:/Opportunity/backend/scripts/seed_head_admin.py#L23-L30): Falls back to `HEAD_ADMIN_EMAIL="admin@opportunityai.com"` and predictable literal `HEAD_ADMIN_PASSWORD="AdminSecure2026!"` whenever env vars are omitted. Also silently **upgrades** an existing non-admin user matching `HEAD_ADMIN_EMAIL` (`user.role = "head_admin"`), clears `must_change_password = False`, and does not validate password strength (`validate_password_policy`) or production mode.
2. [`backend/.env.example`](file:///D:/Opportunity/backend/.env.example#L25-L27): Ships `HEAD_ADMIN_PASSWORD=AdminSecure2026!`.
3. [`backend/scripts/seed_demo_users.py`](file:///D:/Opportunity/backend/scripts/seed_demo_users.py#L14-L46): Hardcodes `("admin@opportunity.ai", ..., "Admin@123456", "head_admin", ...)` and resets existing users to `"Admin@123456"` with `must_change_password=False` without an environment guard. *(Related non-admin seeder [`seed_demo_user.py:30`](file:///D:/Opportunity/backend/scripts/seed_demo_user.py#L30) uses `"DemoPassword123!"` for a student demo user.)*
4. **Router Gap Confirmation:** [`backend/app/api/admin_colleges.py`](file:///D:/Opportunity/backend/app/api/admin_colleges.py#L250-L396) (`college_service.toggle_college_admin_status`) scopes explicitly to `User.role == "college_admin"`, returning `404` for any `head_admin`.

### 1.3 Proposed Safe Replacement for `seed_head_admin.py` & `seed_demo_users.py` *(Design Only)*
- **Remove predictable fallback completely from `seed_head_admin.py`:**
  - Require `HEAD_ADMIN_EMAIL` and `HEAD_ADMIN_PASSWORD` explicitly from environment (fail closed with `sys.exit(1)` if unset, whitespace-only, or failing `validate_password_policy()`).
  - Never match `"AdminSecure2026!"` or `"Admin@123456"` (reject known placeholder passwords).
  - Require `--confirm-promote` flag before upgrading an existing non-`head_admin` account, and set `must_change_password = True` by default on initial provisioning unless `--no-force-change` is explicitly passed in dev.
- **Guard `seed_demo_users.py`:** Refuse execution when `is_production_environment(settings.ENVIRONMENT)` is `True` or `ALLOW_DEMO_SEEDING` is not explicitly enabled, and require `DEMO_ADMIN_PASSWORD` env var (no `"Admin@123456"` literal in `production`/`staging`).

---

## 2. Stage B — Credential Signing Architecture & `k1` Compatibility

### 2.1 Creation & Verification Paths Inspected
- **Issuance:** [`POST /portfolio/credentials/issue/{project_id}`](file:///D:/Opportunity/backend/app/api/portfolio.py#L66-L109) calls [`issue_project_credential()`](file:///D:/Opportunity/backend/app/services/portfolio_verification_service.py#L47-L121) using `settings.get_credential_signing_key()` and `key_id=settings.CREDENTIAL_SIGNING_KEY_ID` (`"k2026_cred_v2"`), storing `canonical_payload` (RFC 8785), `64`-hex HMAC-SHA256 `hmac_signature`, `user_public_id="usr_<sha256[:16]>"`, and an initial `ProjectCredentialEvent` (`sequence_number=1`, `event_type="ISSUED"`).
  - *Minor code drift:* `issue_project_credential()` signature default still reads `key_id: str = "k2026_primary"`.
- **Verification:** [`GET /portfolio/verify/{credential_id}`](file:///D:/Opportunity/backend/app/api/portfolio.py#L111-L124) calls [`verify_project_credential()`](file:///D:/Opportunity/backend/app/services/portfolio_verification_service.py#L159-L231), which accepts only one active `secret_key` plus one optional `legacy_secret_key` **restricted exclusively to `credential.key_id in ("k2026_primary", "k1")`** (`L182`). `settings.get_credential_legacy_signing_key()` rejects reuse of `SECRET_KEY`.
- **Secondary Consumers:** `recruitment_service.py` (`L563, L1006, L1370`) queries `ProjectCredential.user_public_id == str(student.id)`, whereas `badge_service.py`, `academic_intelligence_service.py`, and `talent_discovery_service.py` join via `ProjectCredential.student_project_id == StudentProject.id`.

### 2.2 Exact Empirical Compatibility Findings for All `18` `k1` Records (`opportunity.db`)
Read-only inspection of `project_credentials` (`18` rows) + `project_credential_events` (`0` rows) proved a **critical audit distinction**:
- Every single `k1` row (`urn:uuid:cred-alice-1795011080` through `1795381183`):
  1. Stores synthetic placeholder `hmac_signature = 'sig_alice_proof_123'` (`19` non-hex chars, **not** a `64`-hex HMAC-SHA256 digest).
  2. Stores empty `canonical_payload = '{}'`.
  3. Has `expires_at == issued_at` (already expired on creation day `2026-11-18`–`2026-11-22`).
  4. Has **`0` `ProjectCredentialEvent` rows** (`events=[]`), so `latest_event_type` resolves to `"UNKNOWN"`.
  5. Uses `user_public_id = str(user_id)` (`32`, `36`, ..., `111`).
- **Implication:** None of the `18` `k1` records in `opportunity.db` are genuine cryptographic credentials; `verify_project_credential()` returning `HMAC_SIGNATURE_MISMATCH` (`historical_authenticity=False`, `is_valid=False`) is cryptographically **correct**, and no real historical HMAC signatures are broken by `SEC-009` key separation on this DB. Even so, future **authentic** credentials (`k2026_cred_v2`, `k2026_primary`, real `k1`) still hit the single-legacy-key bottleneck on any **second** rotation (`k2026_cred_v2` -> `k2026_cred_v3`), as proven by `test_sec015_stage_b_k1_placeholder_and_single_legacy_key_rotation_limits`.

### 2.3 Proposed Multi-Key Rotation Ring & Rollback Design *(Design Only)*
1. **Configuration (`config.py`):**
   - Keep `CREDENTIAL_SIGNING_KEY` (active signing secret) + `CREDENTIAL_SIGNING_KEY_ID` (active ID, e.g. `k2026_cred_v2` -> `k2026_cred_v3`).
   - Add `CREDENTIAL_SIGNING_KEYS: str = ""` accepting a JSON object `{"k2026_cred_v2": "<secret>", "k2026_primary": "<secret>"}` of retired **verify-only** keys indexed by `key_id`, alongside backwards-compatible `CREDENTIAL_SIGNING_LEGACY_KEY` fallback mapped to `"k2026_primary"` / `"k1"`.
   - Enforce in `validate_production_secrets()` that every keyring entry meets strength thresholds (`>=32` chars, `>=10` distinct chars, non-default) and is strictly distinct from `SECRET_KEY`.
   - Expose `settings.get_credential_verification_keys() -> dict[str, bytes]` (active `CREDENTIAL_SIGNING_KEY_ID` + parsed `CREDENTIAL_SIGNING_KEYS` + legacy fallback).
2. **Verification Lookup (`portfolio_verification_service.py`):**
   - Update `verify_project_credential(..., verification_keys: dict[str, bytes] | None = None)`:
     - Select candidate key directly by `verification_keys.get(credential.key_id)` when `verification_keys` is provided (always also trying active `secret_key` if `credential.key_id == active_key_id`, and checking `legacy_secret_key` only for `("k2026_primary", "k1")` to preserve full backward compatibility with existing unit tests).
     - Fail closed (`HMAC_SIGNATURE_MISMATCH`) if `credential.key_id` is absent/unknown or signature fails.
   - Align `issue_project_credential` default `key_id` with `"k2026_cred_v2"` (while `portfolio.py` keeps passing `settings.CREDENTIAL_SIGNING_KEY_ID`).
3. **Rollback Safety:**
   - **Zero schema changes** required; old `verify_project_credential(db, id, secret_key, legacy_secret_key=...)` callers keep working identically.
   - Rolling back a key rotation (`k2026_cred_v3` -> `k2026_cred_v2`) simply restores `CREDENTIAL_SIGNING_KEY` / `CREDENTIAL_SIGNING_KEY_ID` while keeping `k2026_cred_v3` inside `CREDENTIAL_SIGNING_KEYS` until all v3 tokens expire or are re-issued.
   - **Stage 2 Rotation Test Matrix (Pre-Specified):** Issue cred under `k1`, rotate to `k2`, issue cred under `k2`, rotate to `k3` (`k1` + `k2` in `CREDENTIAL_SIGNING_KEYS`), verify all 3 (`k1`, `k2`, `k3`) pass, confirm retired key cannot forge a cred claiming another `key_id`, and confirm JWT `SECRET_KEY` fails both signing and verification.

---

## 3. Stage C — Duplicate Router Mounting Analysis

### 3.1 Exact Inventory (`app.openapi()["paths"]` = `267` total paths)
Exactly **two** routers in [`backend/app/main.py`](file:///D:/Opportunity/backend/app/main.py#L163-L176) are mounted twice (`35` duplicate paths):
1. `admin_pilot_router` (`prefix="/admin/pilot"`, **`1` route -> `2` paths**):
   - `/admin/pilot/cohort-overview` (canonical)
   - `/api/admin/pilot/cohort-overview` (duplicate `/api` mount)
2. `recruitment_router` (`prefix="/recruitment"`, **`34` path entries / `36` handlers -> `68` paths**):
   - `/recruitment/*` (`34` canonical paths)
   - `/api/recruitment/*` (`34` duplicate `/api` paths)
- Verified `0` other `/api` vs root duplicate path pairs exist anywhere across all `267` OpenAPI paths.

### 3.2 Consumer Compatibility Scan
- `frontend/src`: **`0`** callers for `/api/recruitment/*` or `/api/admin/pilot/*`; [`frontend/src/lib/api.ts`](file:///D:/Opportunity/frontend/src/lib/api.ts) calls `/recruitment/...` (`44` matches across `frontend/src`) and `/admin/pilot/cohort-overview` (`1` match at `L254`).
- `backend/app`: [`recruitment_service.py`](file:///D:/Opportunity/backend/app/services/recruitment_service.py#L832) notification links point to `/recruitment`.
- `backend/tests`: `92` calls use `/recruitment/...`, **`1`** test calls `/api/recruitment/admin/hr-requests` ([`test_security_batch1a.py:354`](file:///D:/Opportunity/backend/tests/test_security_batch1a.py#L354)), `0` calls use `/api/admin/pilot/*`.

### 3.3 Smallest Safe Consolidation Strategy *(Design Only)*
1. **Before removing `/api` duplicate mounts:** Update [`backend/tests/test_security_batch1a.py:354`](file:///D:/Opportunity/backend/tests/test_security_batch1a.py#L354) from `/api/recruitment/admin/hr-requests` to canonical `/recruitment/admin/hr-requests` (and confirm whether any external webhook/reverse-proxy config sends traffic to `/api/recruitment/*` or `/api/admin/pilot/*`).
2. **Stage 2 Consolidation Option A (Clean Removal — Recommended once external/proxy non-usage is confirmed):** Remove `main.py` lines `164` (`admin_pilot_router, prefix="/api"`) and `176` (`recruitment_router, prefix="/api"`), bringing OpenAPI surface from `267` down to `232` paths with zero frontend impact.
3. **Stage 2 Consolidation Option B (Staged Deprecation Alias if legacy proxy callers exist):** Hide `/api` aliases (`include_in_schema=False, deprecated=True`) for one release while logging hits via warning metric before deletion.
4. **Rollback:** Single-line restoration in `main.py` if any undocumented client relies on `/api/recruitment/*`.

---

## 4. Stage D — Baseline Tests Run & Future Implementation Plan

### 4.1 Non-DB-Mutating Baseline Tests Created & Executed
Created [`backend/tests/test_security_batch11_sec015_stage1.py`](file:///D:/Opportunity/backend/tests/test_security_batch11_sec015_stage1.py) (`3` tests, isolated `:memory:` SQLite, zero live DB changes):
1. `test_sec015_stage_a_seed_empty_password_exits_and_admin_toggle_excludes_head_admin` — **PASSED**
2. `test_sec015_stage_b_k1_placeholder_and_single_legacy_key_rotation_limits` — **PASSED** *(proves synthetic `k1` `'sig_alice_proof_123'` fails closed with `HMAC_SIGNATURE_MISMATCH`, valid legacy `k1` works with `CREDENTIAL_SIGNING_LEGACY_KEY`, and `k2026_cred_v2 -> k2026_cred_v3` rotation fails without Stage 2's keyring)*
3. `test_sec015_stage_c_duplicate_router_inventory_and_parity` — **PASSED** *(proves exact `1` + `34` duplicate paths, auth parity, and `0` frontend `/api/` callers)*

- **Focused Command:** `Set-Location 'D:\Opportunity\backend'; d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch11_sec015_stage1.py -vv -rs` → **`3 passed, 0 failed, 0 skipped`** (`2.24s`).
- **7-Suite Combined Regression Command:** `Set-Location 'D:\Opportunity\backend'; d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch11_sec015_stage1.py tests/test_portfolio_verification.py tests/test_security_batch4_sec009.py tests/test_security_batch1.py tests/test_security_batch1a.py tests/test_recruitment_workflow.py tests/test_zero_paid_ai_compliance.py -q -rs` → **`44 passed, 0 failed, 0 skipped`** (`1` third-party Starlette deprecation warning) in `28.39s`.

### 4.2 Exact Files That Would Change in Future Stage 2 Implementation *(Requires Approval)*
- **Code-Only Stage 2A (Zero DB writes):**
  - `backend/scripts/seed_head_admin.py`, `backend/scripts/seed_demo_users.py`, `backend/.env.example` (remove fallback admin passwords, require explicit strong env passwords, add prod guard).
  - `backend/app/config.py`, `backend/app/api/portfolio.py`, `backend/app/services/portfolio_verification_service.py` (multi-key `CREDENTIAL_SIGNING_KEYS` keyring + rotation verification + default `key_id` alignment).
  - `backend/app/main.py` + `backend/tests/test_security_batch1a.py` (remove or deprecate duplicate `/api` mounts on lines `164`, `176`).
  - `backend/tests/test_security_batch11_sec015_stage2.py` (full rotation, seeder fail-closed, and router consolidation tests).
- **DB-Gated Stage 2B (Requires Cold Backup + Migration `025` + Explicit Operator Approval):**
  - Offline admin hygiene & audit script (`backend/scripts/cleanup_sec015_admin_sprawl.py` with `--dry-run` / `--apply`): deactivate the `21` orphaned `admin_<epoch>@opportunity.ai` accounts + `admin_1dd8d1@opportunity.internal` (+ `admin@opportunity.ai` for prod) via `is_active=False` + `invalidate_user_tokens()`, and mark test `k1` placeholder credentials (`sig_alice_proof_123`) inactive/superseded or clean test rows if desired.

### 4.3 Remaining Risks & Required Approvals Before Stage 2
1. **Migration `025` Prerequisite:** Deactivating active admin accounts with `invalidate_user_tokens()` requires Alembic migration `025_auth_token_revocation` to be applied first on the target DB (with cold backup).
2. **External `/api/recruitment` or `/api/admin/pilot` Proxy Assumption:** Confirm no external script, Postman collection, or ingress rewrite relies on `/api/recruitment/*` before removing `main.py:164,176`.
3. **Production Deployment / `.env` Update:** Operators must rotate `admin@opportunityai.com` password out-of-band before staging/prod promotion and avoid copying the `21` dev E2E accounts into production snapshots.

---

## 5. Main DB, Git, Flags & Pilot Integrity Confirmation

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes (unchanged)
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** (unchanged)
  - `PRAGMA integrity_check`: **`[('ok',)]`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`** (`025` not applied)
  - Active `head_admin` rows: **`24`** (unmodified); `project_credentials` rows: **`18`** (unmodified)
- **Git State:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (`258` dirty/untracked entries: `257` preserved + `1` new test file; zero Git history/config mutations).
- **Flags, Live Ports & Pilot Isolation:** `ENVIRONMENT=development`, `AI_MOCK_MODE=True`, `ALLOW_UNSAFE_HOST_EXECUTION=False`; ports `8000: True`, `3000: True`, `8001: True`, `3001: True`; Pilot DB untouched ([pilot_live.db](file:///D:/Opportunity-Pilot/backend/pilot_live.db) `8,290,304` bytes, `LastWriteTime` `08-12-2026 14:51:59`).

**Stopped cleanly before any live DB write, admin account mutation, key rotation, or route deletion. Awaiting explicit approval to proceed to SEC-015 Stage 2 (code-only vs DB-gated).**
