# OpportunityAI Main — SEC-015 and SEC-016 Read-Only Assessment

**Assessment Mode:** Strictly Read-Only (zero source, test, configuration, database, or Git modifications)  
**Target Workspace:** `D:\Opportunity`  
**Date:** 2026-12-09  
**Baseline Documents Reviewed:**
- [`MAIN_SECURITY_AUDIT_REPORT.md`](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md)
- [`MAIN_SECURITY_REMEDIATION_PLAN.md`](file:///D:/Opportunity/docs/MAIN_SECURITY_REMEDIATION_PLAN.md)
- [`MAIN_SECURITY_HANDOVER.md`](file:///D:/Opportunity/docs/MAIN_SECURITY_HANDOVER.md)
- [`MAIN_SECURITY_BATCH9A_SEC014A_REMEDIATION_REPORT.md`](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH9A_SEC014A_REMEDIATION_REPORT.md) (plus Batches 1–9 for cross-batch dependency verification)

---

## 1. SEC-015 Assessment

### 1.1 Exact Audit Title & Severity
> **`SEC-015` — Privileged Account Sprawl, Single Credential Signing Key (`k1`), and Duplicate Router Mounting**  
> **Severity & Confidence:** `Low | Confirmed` ([`MAIN_SECURITY_AUDIT_REPORT.md`](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md#L295-L308))

### 1.2 Affected Files, Database State & Code Paths
1. **Privileged `head_admin` Account Sprawl:**
   - [`D:\Opportunity\backend\opportunity.db`](file:///D:/Opportunity/backend/opportunity.db) (`users` table, inspected via `?mode=ro`): **`24` active `head_admin` accounts** (`is_active=1`, `must_change_password=0`), compared against `3` `college_admin` (`2` with `must_change_password=0`, `1` with `must_change_password=1`), `20` `hr`, `6` `hr_pending`, and `60` `student` accounts (`113` total users).
   - Specifically, the `24` `head_admin` rows consist of IDs `5` (`admin@opportunityai.com`), `11` (`admin@opportunity.ai`), `52` (`admin_1dd8d1@opportunity.internal`), and **`21` timestamped test/smoke accounts** (`admin_<epoch>@opportunity.ai`, IDs `22`–`110`) created between `2026-11-18` and `2026-11-22`.
   - [`backend/scripts/seed_head_admin.py`](file:///D:/Opportunity/backend/scripts/seed_head_admin.py#L23-L30) falls back to `HEAD_ADMIN_EMAIL=admin@opportunityai.com` and `HEAD_ADMIN_PASSWORD=AdminSecure2026!` (also listed in [`backend/.env.example`](file:///D:/Opportunity/backend/.env.example#L25-L27)) when env vars are unset.
   - [`backend/app/api/admin_colleges.py`](file:///D:/Opportunity/backend/app/api/admin_colleges.py#L250-L396) provides list/reset/deactivate endpoints for `college_admin` only; there is no API endpoint or maintenance script to audit or deactivate stale `head_admin` accounts.
2. **Credential Signing Key Registry & Historical `k1` Credentials:**
   - `project_credentials` table in `opportunity.db`: all **`18`** rows carry `key_id='k1'`.
   - [`backend/app/config.py`](file:///D:/Opportunity/backend/app/config.py#L129-L131): Defines single active `CREDENTIAL_SIGNING_KEY`, `CREDENTIAL_SIGNING_KEY_ID="k2026_cred_v2"`, and single optional `CREDENTIAL_SIGNING_LEGACY_KEY=""` (`L213-L227`).
   - [`backend/app/api/portfolio.py`](file:///D:/Opportunity/backend/app/api/portfolio.py#L86-L123): Passes one active key (`settings.get_credential_signing_key()`) and one legacy key (`settings.get_credential_legacy_signing_key()`).
   - [`backend/app/services/portfolio_verification_service.py`](file:///D:/Opportunity/backend/app/services/portfolio_verification_service.py#L47-L54): Default parameter on `issue_project_credential` remains `key_id: str = "k2026_primary"`, and `verify_project_credential()` (`L159-L187`) only checks one active key plus `legacy_secret_key` restricted to `credential.key_id in ("k2026_primary", "k1")`, without a `key_id -> key` keyring supporting multiple key rotations or asymmetric signatures.
3. **Duplicate Router Mounting:**
   - [`backend/app/main.py`](file:///D:/Opportunity/backend/app/main.py#L163-L164): `admin_pilot_router` (`prefix="/admin/pilot"`) is included at both root and `prefix="/api"`.
   - [`backend/app/main.py`](file:///D:/Opportunity/backend/app/main.py#L175-L176): `recruitment_router` (`prefix="/recruitment"`) is included at both root and `prefix="/api"`.
   - Cross-codebase prefix scan:
     - `frontend/src`: **`0`** callers for `/api/recruitment/` or `/api/admin/pilot/`; [`frontend/src/lib/api.ts`](file:///D:/Opportunity/frontend/src/lib/api.ts) uses root paths (`/recruitment/...`, `44` matches across `src`; `/admin/pilot/cohort-overview`, `1` match).
     - `backend/tests`: `92` calls to `/recruitment/...` and **`1`** test calling `/api/recruitment/admin/hr-requests` ([`test_security_batch1a.py:354`](file:///D:/Opportunity/backend/tests/test_security_batch1a.py#L354)); `0` calls to `/api/admin/pilot/...`.

### 1.3 Status of Prior Batch Remediations
- **Classification:** **`PARTIALLY FIXED`**
  - **Already Fixed (Batch 4 / `SEC-009`):** Credential HMAC signing was decoupled from JWT `SECRET_KEY` via dedicated `CREDENTIAL_SIGNING_KEY` (`k2026_cred_v2`), independent `CREDENTIAL_SIGNING_LEGACY_KEY` verification fallback, and strict `@model_validator validate_production_secrets()` in `config.py`.
  - **Still OPEN:**
    1. `24` active `head_admin` accounts remain active in `opportunity.db`.
    2. Key-rotation registry (`key_id`-indexed keyring across multiple historical keys) is absent (`verify_project_credential` supports only 1 active + 1 legacy key, and `18` DB credentials still carry `key_id='k1'` while `CREDENTIAL_SIGNING_LEGACY_KEY` is empty and refuses `SECRET_KEY`).
    3. Duplicate mounting of `admin_pilot_router` and `recruitment_router` at both root and `/api` remains in `main.py`.

### 1.4 Realistic Exploit Scenario & Impact
- **Admin Sprawl (`users`):** If `opportunity.db` (or a snapshot containing those `21` orphaned `admin_<ts>@opportunity.ai` accounts and `admin@opportunityai.com`) is promoted to staging/production, an attacker compromising or brute-forcing any single legacy/test `head_admin` credential (e.g., seeded with `AdminSecure2026!`) gains platform-wide super-admin control across all colleges, audit logs, syllabus/test-set authoring, and HR approvals.
- **Single-Legacy-Key Limit (`k1` / `project_credentials`):** Rotating `CREDENTIAL_SIGNING_KEY` more than once (`k2026_cred_v2` -> `k2026_cred_v3`) invalidates all previously issued `k2026_cred_v2` credentials because only one active key plus `"k1"`/`"k2026_primary"` are accepted. In addition, historical `k1` rows originally signed under the pre-`SEC-009` key cannot verify once `SECRET_KEY` is rotated away unless explicitly migrated or mapped via a retired keyring entry.
- **Duplicate Router Mounting:** Maintaining two path prefixes (`/recruitment/*` and `/api/recruitment/*`) increases OpenAPI surface area and risks future proxy/WAF/rate-limit/CORS path rules matching only one prefix while bypassing the mirror mount.

### 1.5 Smallest Safe Remediation Plan
1. **Multi-Key Credential Ring (Code-Only, Zero DB Mutation):**
   - Add `CREDENTIAL_SIGNING_KEYS: str = ""` (JSON object or `kid=secret` mapping) + parser in `Settings` (with production validator forbidding reuse of `SECRET_KEY` and weak keys), preserving `CREDENTIAL_SIGNING_KEY` + `CREDENTIAL_SIGNING_KEY_ID` as the active issuer key and `CREDENTIAL_SIGNING_LEGACY_KEY` as a fallback alias.
   - Update `verify_project_credential()` in `portfolio_verification_service.py` to look up `credential.key_id` in the configured verification keyring cleanly (falling back cleanly without hardcoding only two `key_id` strings), and align `issue_project_credential` default `key_id` with `settings.CREDENTIAL_SIGNING_KEY_ID`.
2. **Router Prefix Consolidation (Code-Only):**
   - Keep canonical root mounts (`/admin/pilot/*`, `/recruitment/*`) since `frontend/src` uses root prefixes exclusively, or provide explicit deprecation/redirect vs single canonical prefix after updating the single test at `test_security_batch1a.py:354`. *(Safest zero-breakage step if external callers still hit `/api/recruitment`: log/mark `/api` alias as `include_in_schema=False, deprecated=True` first, or drop duplicate mounts cleanly if no external `/api/recruitment` or `/api/admin/pilot` webhook/client exists.)*
3. **Privileged Account Cleanup & Key Migration Script (Explicit DB-Approval Gated):**
   - Do **not** alter `opportunity.db` automatically. Prepare a dry-run/apply offline maintenance script (requiring explicit DB backup + operator sign-off) that:
     - Lists non-canonical `head_admin` accounts (`admin_1795...`, duplicate seed emails), deactivates (`is_active=False`) and calls `invalidate_user_tokens()` on unapproved accounts, and rotates credentials (`must_change_password=True` or fresh random password) on retained admin accounts.
     - Audits/re-signs `key_id='k1'` credentials in `project_credentials` only under approved maintenance if historical continuity is required.
   - Remove default literal `AdminSecure2026!` fallback from `seed_head_admin.py` (require explicit `HEAD_ADMIN_PASSWORD` env var).

### 1.6 Focused Tests & Regression Suites
- **New Focused Tests (`tests/test_security_batch10_sec015.py`):**
  - Multi-key rotation: issue under `k2026_cred_v2`, rotate active key to `k2026_cred_v3` while keeping `k2026_cred_v2` in `CREDENTIAL_SIGNING_KEYS`, assert both old and new credentials verify `is_valid=True` without depending on JWT `SECRET_KEY`; assert unknown `key_id` or `SECRET_KEY` fails with `HMAC_SIGNATURE_MISMATCH`.
  - Router consolidation test verifying canonical `/recruitment/*` and `/admin/pilot/*` routes behave identically and deprecated/removed duplicate mounts behave as specified.
  - Seed script safety test confirming `seed_head_admin.py` fails closed when `HEAD_ADMIN_PASSWORD` is empty/unset rather than creating default-password accounts.
- **Existing Regression Suites:** `tests/test_portfolio_verification.py`, `tests/test_security_batch4_sec009.py`, `tests/test_recruitment_workflow.py`, `tests/test_security_batch1.py`, `tests/test_security_batch1a.py`.

### 1.7 Dependencies & Deployment Requirements
- Requires **explicit DB maintenance approval + cold backup** before modifying `users` (`head_admin` pruning) or `project_credentials` (`k1` rows) in `opportunity.db` / Pilot DBs.
- Coordinates directly with `SEC-009` secrets setup (`CREDENTIAL_SIGNING_KEY`, `CREDENTIAL_SIGNING_KEYS`, migration `025_auth_token_revocation` for `invalidate_user_tokens()`).

---

## 2. SEC-016 Assessment

### 2.1 Exact Audit Title & Severity
> **`SEC-016` — Workspace Leftover Files & Unpinned Dependency Ranges**  
> **Severity & Confidence:** `Low | Confirmed` ([`MAIN_SECURITY_AUDIT_REPORT.md`](file:///D:/Opportunity/docs/MAIN_SECURITY_AUDIT_REPORT.md#L311-L320))

### 2.2 Affected Files & Artifacts
1. **Workspace Leftover / Scratch Files (Verified Present on Disk):**
   - Repo root `D:\Opportunity\`:
     - [`opportunity.db`](file:///D:/Opportunity/opportunity.db) (`0` bytes, untracked)
     - [`PID`](file:///D:/Opportunity/PID) (`52` bytes, untracked — stale Pilot PID text `'Port 8001 - 12436 (python)\nPort 3001 - 13652 (node)\n'`)
     - `D:\Opportunity\'` (`0` bytes, untracked scratch file)
     - `D:\Opportunity\powershell.cmd` (`71` bytes, ignored by `.gitignore`)
   - Backend `D:\Opportunity\backend\`:
     - `0])`, `15).all()])`, `2')` (`0` bytes each; `2')` appears untracked in `git status -s`)
     - `powershell.cmd` (`71` bytes, ignored)
     - `opportunity.db.bak` (`36,864` bytes, ignored) and `opportunity_backup_pre_integrity_recovery_20261118_112257.db` (`64,253,952` bytes, ignored — living outside `backend/backups/`)
   - Frontend `D:\Opportunity\frontend\`:
     - [`StatusCode`](file:///D:/Opportunity/frontend/StatusCode) (`94` bytes — **currently tracked in Git** via `git ls-files`!)
     - `powershell.cmd` (`71` bytes, ignored)
   - Minor `.gitignore` syntax flaw: lines `54`, `55`, `57` contain leading spaces (`  *.bak`, `  .env.local`, `  .env.*.local`) before clean lines `58`–`60`.
2. **Dependency Manifests & Lockfiles:**
   - [`backend/requirements.txt`](file:///D:/Opportunity/backend/requirements.txt#L1-L12): Lists only `12` top-level open ranges (`>=` / `<`, and `google-genai>=1.0.0` with no upper bound), has **no lockfile** (`requirements.lock` / `constraints.txt` / hash lock), and **completely omits `rfc8785`**, even though [`portfolio_verification_service.py:8`](file:///D:/Opportunity/backend/app/services/portfolio_verification_service.py#L8) imports `rfc8785` at module load time (`rfc8785==0.1.4` is installed in `.venv` alongside `61` total distributions). Fresh installs strictly from `backend/requirements.txt` will fail `import rfc8785`.
   - [`frontend/package.json`](file:///D:/Opportunity/frontend/package.json#L11-L27): Uses caret (`^`) ranges (`"next": "^14.2.15"`), though [`frontend/package-lock.json`](file:///D:/Opportunity/frontend/package-lock.json) (`55,985` bytes, `lockfileVersion: 3`, tracked in Git) locks `next` to `14.2.35`.
   - Online vulnerability scans (`pip-audit`, online `npm audit`) remain unexecuted due to offline/airgapped assessment constraints (`pip-audit` is not installed in `.venv`; `npm audit --offline` only checked local cache).

### 2.3 Status of Prior Batch Remediations
- **Classification:** **`PARTIALLY FIXED`** *(predominantly **OPEN**)*
  - **Partial Mitigations Already Present:**
    - [`Settings.resolved_database_url`](file:///D:/Opportunity/backend/app/config.py#L257-L265) and [`backend/alembic/env.py:22`](file:///D:/Opportunity/backend/alembic/env.py#L22) resolve `sqlite:///./opportunity.db` relative to `BACKEND_DIR` rather than process CWD, preventing FastAPI/Alembic startups from repo root from recreating `D:\Opportunity\opportunity.db`.
    - [`.gitignore`](file:///D:/Opportunity/.gitignore#L34-L41) now excludes `*.db-wal`, `*.db-shm`, `*.sqlite3-wal`, `*.sqlite3-shm`, `.runtime/`, and `.auth_throttle.db*` (added in `SEC-014A`).
    - [`frontend/package-lock.json`](file:///D:/Opportunity/frontend/package-lock.json) exists and pins `next@14.2.35`.
  - **Still OPEN:**
    - Every leftover empty/scratch/stale-PID/ad-hoc `.bak`/root-`.db` file cited in `SEC-016` remains on disk (plus `D:\Opportunity\'`, wrapper `powershell.cmd` files, and tracked `frontend/StatusCode`).
    - `backend/requirements.txt` remains unpinned (`>=` ranges), lacks a lockfile, and is missing `rfc8785`.
    - Online `pip-audit` and `npm audit` advisory checks for `61` Python packages and `next@14.2.35` remain pending.

### 2.4 Realistic Exploit Scenario & Impact
- **Build/Deploy Failure & Supply-Chain Drift:** Rebuilding a fresh staging/CI Python environment from `backend/requirements.txt` either fails on startup (`ModuleNotFoundError: No module named 'rfc8785'`) or pulls unvetted minor/major releases (for instance `google-genai>=1.0.0` or new `fastapi`/`sqlalchemy`/`pyjwt` versions) that introduce breaking behavior or security regressions. Similarly, running `npm install` instead of `npm ci` can drift caret ranges in `package.json`.
- **Operator/Script DB Confusion:** An operator or standalone script invoked from `D:\Opportunity` inspecting or backing up `./opportunity.db` hits the `0`-byte root database instead of `backend/opportunity.db`, causing failed migrations/queries or corrupted backup expectations. Tracked `frontend/StatusCode` and stale `PID` can mislead deployment scripts or expose local port topologies.

### 2.5 Smallest Safe Remediation Plan
1. **Clean Workspace Scratch Artifacts (Non-DB Code/Repo Hygiene):**
   - Remove zero-byte/malformed scratch artifacts (`D:\Opportunity\opportunity.db`, `D:\Opportunity\'`, `D:\Opportunity\PID`, `D:\Opportunity\backend\0])`, `D:\Opportunity\backend\15).all()])`, `D:\Opportunity\backend\2')`, wrapper `powershell.cmd` files if unneeded) after verifying zero active process handles (`PID` references historical `12436`/`13652`).
   - Untrack/remove `frontend/StatusCode` cleanly with user-approved Git cleanup (note: no `git` reset/commit/clean without approval).
   - Move `backend/opportunity.db.bak` and `backend/opportunity_backup_pre_integrity_recovery_20261118_112257.db` into `backend/backups/` (not repo/backend root) **only with explicit maintenance sign-off**; leave live `backend/opportunity.db` untouched.
   - Clean leading whitespace on lines `54`, `55`, `57` of `.gitignore`.
2. **Fix & Pin Backend Dependencies:**
   - Add missing `rfc8785==0.1.4` to `backend/requirements.txt` and generate a reproducible pinned lockfile (`backend/requirements.lock` via `pip freeze` from `.venv`, matching all `61` tested distributions) while keeping `requirements.txt` readable with verified ranges or exact pins.
   - Enforce `npm ci` (against `frontend/package-lock.json`) in CI/deployment docs/scripts; optionally tighten `package.json` `next` floor if online audit flags `14.2.35`.
3. **Add Hygiene & Startup Guards (Code/CI Tests):**
   - Add a test confirming `portfolio_verification_service` runtime dependencies (`rfc8785`, etc.) are declared in `backend/requirements.txt` and pinned in `requirements.lock`, and confirming `Settings(DATABASE_URL="sqlite:///./opportunity.db").resolved_database_url` always points inside `backend/` even when invoked from repo root or temp CWD.
4. **Online Advisory Audit (Deployment Gate):**
   - Run `pip-audit -r backend/requirements.lock` and `npm audit` (online) in an internet-enabled build environment before staging/production release (cannot run offline cleanly).

### 2.6 Focused Tests & Regression Suites
- **New Focused Tests (`tests/test_security_batch10_sec016.py`):**
  - Verify all third-party imports under `backend/app/` (including `rfc8785`, `bcrypt`, `jwt`, `pydantic`, `fastapi`, `sqlalchemy`) are declared in `requirements.txt` / pinned in `requirements.lock`.
  - Verify `Settings(DATABASE_URL="sqlite:///./opportunity.db").resolved_database_url` never points to repo-root `D:\Opportunity\opportunity.db` regardless of `os.getcwd()`.
  - Verify repo root and `backend/` contain no malformed scratch filenames or `0`-byte `opportunity.db`.
- **Existing Regression Suites:** Full backend security baseline (`SEC-001`–`SEC-014A`), `tests/test_zero_paid_ai_compliance.py`, frontend `node --test tests/sec010.test.mjs tests/sec013.test.mjs`, `npx tsc --noEmit`, and isolated `next build`.

### 2.7 Dependencies & Deployment Requirements
- No DB schema migration required for `SEC-016`.
- Requires operator approval for deleting/moving leftover `.bak` files in `backend/` and untrack/commit actions in Git, plus internet access in CI/build for online `pip-audit` and `npm audit`.

---

## 3. Cross-Check: `SEC-001`–`SEC-014A` Unresolved Dependencies Affecting `SEC-015` / `SEC-016`

Review of Batch 1–9A reports (`SEC-001` through `SEC-014A`) identified the following direct overlaps and unresolved dependencies:

| Source Batch | Unresolved Dependency / Note | Direct Impact on `SEC-015` / `SEC-016` |
|---|---|---|
| **`SEC-002` (Batch 2)** | Historical `ConceptUnderstandingRecord` / `UnderstandingAttemptHistory` rows in `opportunity.db` were left untouched under the no-DB-mutation boundary. | Similar governance pattern to `SEC-015` (`24` `head_admin` users & `18` `k1` credentials): DB cleanup/recomputation requires one consolidated approved offline maintenance window + backup. |
| **`SEC-008` (Batch 3) / `SEC-011` (Batch 5)** | Docker daemon not installed on Windows host; `24` catalog project templates lack executable `test_files` bundles; `python:3.11-slim`, `openjdk:21-slim`/`eclipse-temurin:21-jdk-alpine`, `node:20-alpine` need Docker smoke test. | When pinning dependencies for `SEC-016`, Docker container base images (ideally digest-pinned) and project runner image configs are part of full build reproducibility. |
| **`SEC-009` (Batch 4)** | Migration `025_auth_token_revocation` (`user_token_states`, `revoked_tokens`) is **not yet applied** to `opportunity.db`; `CREDENTIAL_SIGNING_LEGACY_KEY` is unset (`""`) and refuses `SECRET_KEY` reuse; `backend/.env.example` lacks the new SEC-009/SEC-014 variables. | **Directly blocks `SEC-015` live deployment:** calling `invalidate_user_tokens()` during `head_admin` pruning requires migration `025` to be applied first; verifying historical `k1` rows in `project_credentials` requires explicit key migration or `CREDENTIAL_SIGNING_KEYS` keyring support (`SEC-015`). Updating `.env.example` aligns cleanly with `SEC-016` workspace hygiene. |
| **`SEC-013` + Corrective (Batch 8)** | Live frontend on port `3000` has not yet run a fresh `next build`; cross-origin `Bearer` tokens in `localStorage`/`sessionStorage` remain until single-origin reverse-proxy cookie routing is adopted. | Overlaps `SEC-016` frontend `npm ci` + `next@14.2.35` online advisory audit and deployment build window; duplicate router cleanup in `SEC-015` must keep `/api` vs root proxy routing aligned with `SEC-013` reverse-proxy rules. |
| **`SEC-014` / `SEC-014A` (Batch 9 / 9A)** | `SEC-014A` already added `.db-wal`/`.db-shm`/`.runtime/`/`.auth_throttle.db*` exclusions to `.gitignore`; deferred `$bsha256$` password upgrade path; noted missing online HIBP/CVE checks. | Complements `SEC-016` `.gitignore` cleanup; future `$bsha256$` migration would share the same approved maintenance/migration window as migration `025` and `SEC-015` DB cleanup. |

---

## 4. Integrity Verification (Read-Only Snapshot)

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** (unchanged)
  - `PRAGMA integrity_check`: **`[('ok',)]`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`** (migrations `023`–`025` not applied to live DB)
- **Git State (`D:\Opportunity`):**
  - Branch: **`integration/phase1-phase2-mastery`**
  - HEAD: **`02fa0a1ec81c4631443a82fbafc91ead3b843f70`**
  - Working tree: **`257`** existing modified/untracked entries preserved (`git status -s`), zero Git mutations performed.
- **Runtime Flags (`backend/app/config.py` + `backend/.env`):**
  - `ENVIRONMENT`: **`development`**
  - `AI_MOCK_MODE`: **`True`**
  - `ALLOW_UNSAFE_HOST_EXECUTION`: **`False`**
  - `CREDENTIAL_SIGNING_KEY_ID`: **`k2026_cred_v2`** (`CREDENTIAL_SIGNING_LEGACY_KEY` unset)
  - `TRUST_PROXY_HEADERS`: **`False`**
- **Active Ports (`127.0.0.1`):**
  - `8000`: **`True`**, `3000`: **`True`**, `8001`: **`True`**, `3001`: **`True`** (all live Main and Pilot services untouched).
- **Pilot Database (`D:\Opportunity-Pilot\backend\pilot_live.db`):**
  - Size: **`8,290,304`** bytes
  - `LastWriteTime`: **`08-12-2026 14:51:59`** (untouched).

---

**Next Step:** Assessment complete and stopped cleanly without modifying code, tests, configurations, or databases. Awaiting explicit approval before implementing `SEC-015` and/or `SEC-016` (and specifying whether DB-mutating cleanup steps are included or deferred).
