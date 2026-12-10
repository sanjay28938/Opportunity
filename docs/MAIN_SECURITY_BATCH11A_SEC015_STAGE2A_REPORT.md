# OpportunityAI Main — SEC-015 Stage 2A Remediation Report (Code-Only)

**Scope:** Reversible, code-only `SEC-015` remediation (`D:\Opportunity` Main only; zero live DB mutations, zero `head_admin` account changes, zero stored credential/key re-signing, zero migration `025` application, zero file deletions, zero Git history mutations, zero service restarts)  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  
**Date:** 2026-12-09

---

## 1. Exact Changes Implemented

### A. Seed Credential Security
- [`backend/scripts/seed_head_admin.py`](file:///D:/Opportunity/backend/scripts/seed_head_admin.py)
  - Removed predictable fallback `HEAD_ADMIN_EMAIL="admin@opportunityai.com"` and `HEAD_ADMIN_PASSWORD="AdminSecure2026!"`.
  - Added `validate_privileged_seed_password()` requiring explicit non-empty configuration, `validate_password_policy()` conformance (`<= 72` UTF-8 bytes, NFKC weak/whitespace guards), explicit rejection of `_FORBIDDEN_SEED_PASSWORDS` (`AdminSecure2026!`, `Admin@123456`, etc.), minimum length `12` characters, and `>= 3` character classes (`upper`, `lower`, `digit`, `symbol`).
  - Fails closed (`sys.exit(1)`) on missing/invalid `HEAD_ADMIN_EMAIL` or weak/missing password, requires `--confirm-promote` (or `ALLOW_ADMIN_ROLE_PROMOTION=true`) before elevating any existing non-`head_admin` account, enforces `must_change_password=True` by default (always `True` in production/staging), and never prints plain-text credentials.
- [`backend/scripts/seed_demo_users.py`](file:///D:/Opportunity/backend/scripts/seed_demo_users.py) & [`backend/scripts/seed_demo_user.py`](file:///D:/Opportunity/backend/scripts/seed_demo_user.py)
  - Guarded both scripts via `is_production_environment(settings.ENVIRONMENT)` (fail closed in `production`/`prod`/`staging`) and explicit `ALLOW_DEMO_SEEDING=true` opt-in in development.
  - Removed hardcoded `"Admin@123456"`, `"Student@123"`, and `"DemoPassword123!"` passwords; now require explicit `DEMO_ADMIN_PASSWORD` / `DEMO_STUDENT_PASSWORD` / `DEMO_USER_PASSWORD` environment variables passing policy checks, and removed `seed_demo_user.py`'s stdout password print.
- [`backend/.env.example`](file:///D:/Opportunity/backend/.env.example)
  - Cleared placeholder `SECRET_KEY` and `HEAD_ADMIN_PASSWORD=AdminSecure2026!`; added safe empty placeholders and documentation for `CREDENTIAL_SIGNING_KEY`, `CREDENTIAL_SIGNING_KEY_ID`, `CREDENTIAL_SIGNING_KEYS`, `CREDENTIAL_SIGNING_LEGACY_KEY`, `CHALLENGE_SIGNING_KEY`, `TRUST_PROXY_HEADERS`, `TRUSTED_PROXY_IPS`, `AUTH_THROTTLE_DB_PATH`, and `ALLOW_UNSAFE_HOST_EXECUTION=false`.

### B. Credential Signing Key Ring
- [`backend/app/config.py`](file:///D:/Opportunity/backend/app/config.py)
  - Added `CREDENTIAL_SIGNING_KEYS: str = ""` (JSON object mapping retired verify-only `key_id -> secret`), `_parse_credential_signing_keys()`, and `get_credential_verification_keys()`.
  - Updated `validate_production_secrets()` to validate `CREDENTIAL_SIGNING_KEY_ID`, reject malformed JSON or active-`key_id` secret collisions, enforce `_MIN_PROD_SECRET_LENGTH` (`32`) / entropy on `CREDENTIAL_SIGNING_LEGACY_KEY` and every `CREDENTIAL_SIGNING_KEYS[kid]` entry in production/staging, and reject any key matching JWT `SECRET_KEY`.
  - `get_credential_verification_keys()` keeps `CREDENTIAL_SIGNING_KEY_ID` authoritatively bound to `CREDENTIAL_SIGNING_KEY`, skips any keyring entry equal to JWT `SECRET_KEY`, and includes `"k2026_primary"` / `"k1"` **only** when `CREDENTIAL_SIGNING_LEGACY_KEY` (or explicit keyring entry) is configured.
- [`backend/app/services/portfolio_verification_service.py`](file:///D:/Opportunity/backend/app/services/portfolio_verification_service.py)
  - Updated `issue_project_credential` default `key_id` to `"k2026_cred_v2"` while preserving active `CREDENTIAL_SIGNING_KEY_ID` signing from `portfolio.py`.
  - Updated `verify_project_credential(..., verification_keys=..., active_key_id=...)` with `_is_valid_hex_sha256_signature()` (`64` hex chars) and strict `key_id`-indexed lookup: active `key_id` uses `secret_key`, retired IDs look up `verification_keys[cred_key_id]`, legacy `"k2026_primary"`/`"k1"` check `legacy_secret_key` only when explicitly provided, and unknown/missing/empty `key_id` or synthetic signatures (e.g., `'sig_alice_proof_123'`) fail closed with `HMAC_SIGNATURE_MISMATCH` without key substitution.
- [`backend/app/api/portfolio.py`](file:///D:/Opportunity/backend/app/api/portfolio.py)
  - Wired `settings.get_credential_verification_keys()` and `active_key_id=settings.CREDENTIAL_SIGNING_KEY_ID` into `GET /portfolio/verify/{credential_id}`.

### C. Duplicate Router Mounts & Compatibility Analysis
- [`backend/app/main.py`](file:///D:/Opportunity/backend/app/main.py#L163-L178)
  - Marked the two compatibility alias mounts (`admin_pilot_router` with `prefix="/api"` [`1` path] and `recruitment_router` with `prefix="/api"` [`34` paths]) as `include_in_schema=False, deprecated=True`.
  - **Compatibility evidence & rationale for deferring hard deletion:**
    - Full repository scan confirmed `frontend/src` uses root paths exclusively (`44` `/recruitment/` hits, `1` `/admin/pilot/` hit, `0` `/api/` prefix hits).
    - However, pre-existing regression test [`backend/tests/test_security_batch1a.py:354`](file:///D:/Opportunity/backend/tests/test_security_batch1a.py#L354) explicitly verifies `GET /api/recruitment/admin/hr-requests` returns `403`, and no Nginx/Caddy/Traefik ingress config exists in `D:\Opportunity` to prove zero live reverse-proxy calls to `/api/recruitment/*` or `/api/admin/pilot/*`.
    - Setting `include_in_schema=False, deprecated=True` removes all `35` duplicate paths from `app.openapi()["paths"]` (`267 -> 232` documented paths), keeps root frontend paths canonical, preserves `test_security_batch1a.py` untouched, and avoids breaking potential proxy traffic until live access logs confirm zero `/api/` usage.

### D. Tests Updated / Created
- [`backend/tests/test_security_batch11_sec015_stage1.py`](file:///D:/Opportunity/backend/tests/test_security_batch11_sec015_stage1.py): Updated Stage C OpenAPI inventory assertion to confirm `/api/admin/pilot/*` and `/api/recruitment/*` are excluded from `app.openapi()["paths"]` (`0` duplicate OpenAPI pairs) while preserving HTTP RBAC parity on compatibility aliases.
- [`backend/tests/test_security_batch11a_sec015_stage2a.py`](file:///D:/Opportunity/backend/tests/test_security_batch11a_sec015_stage2a.py) *(new — 16 test cases covering all Stage 2A Scope A & B requirements)*.

---

## 2. Verification Test Results (Post-Final Edit)

1. **Focused SEC-015 Stage 1 & Stage 2A Suites:**
   - Command: `Set-Location 'D:\Opportunity\backend'; d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch11_sec015_stage1.py tests/test_security_batch11a_sec015_stage2a.py -vv -rs`
   - Result: **`19 passed, 0 failed, 0 skipped`** (`1` Starlette `httpx2` deprecation warning) in `8.18s`.
2. **14-Suite Regression Run (`SEC-015` + Portfolio Verification + `SEC-009` + `SEC-001`–`SEC-007` + Recruitment + Zero-Paid-AI):**
   - Command: `Set-Location 'D:\Opportunity\backend'; d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch11_sec015_stage1.py tests/test_security_batch11a_sec015_stage2a.py tests/test_portfolio_verification.py tests/test_security_batch4_sec009.py tests/test_security_batch1.py tests/test_security_batch1a.py tests/test_talent_discovery_phase6.py tests/test_badges_and_profiles_phase4.py tests/test_adaptive_learning_phase3e.py tests/test_project_cui_bridge.py tests/test_idea_board.py tests/test_recruitment_workflow.py tests/test_student_recruitment_prep.py tests/test_zero_paid_ai_compliance.py -q -rs`
   - Result: **`92 passed, 0 failed, 0 skipped`** (`1` Starlette `httpx2` deprecation warning) in `61.62s`.
3. **Frontend Checks:** Not required (`0` frontend files modified).

---

## 3. Remaining Risks & Stage 2B Approval Gates

1. **Live Database `head_admin` Sprawl & Placeholder Credentials (`Stage 2B`):** `opportunity.db` still contains `24` active `head_admin` users (`21` ephemeral E2E `admin_<epoch>@opportunity.ai` accounts, `1` `@opportunity.internal` smoke admin, `1` seeded demo admin `admin@opportunity.ai`, plus primary `admin@opportunityai.com`) and `18` synthetic `k1` `project_credentials` rows (`sig_alice_proof_123`). All were preserved untouched per Stage 2A boundaries; cleaning/deactivating test admins via `invalidate_user_tokens()` requires **explicit approval + cold DB backup + Alembic migration `025`**.
2. **Duplicate `/api` Compatibility Aliases:** Runtime endpoints remain reachable under `/api/admin/pilot/*` and `/api/recruitment/*` (`include_in_schema=False, deprecated=True`). Complete removal is deferred until ingress/access logs confirm zero external or reverse-proxy dependency and `test_security_batch1a.py:354` is formally approved for update.
3. **Production Deployment Rollout:** Populate strong unique values for `SECRET_KEY`, `CREDENTIAL_SIGNING_KEY`, `CREDENTIAL_SIGNING_KEY_ID`, and retired `CREDENTIAL_SIGNING_KEYS` (if rotating active keys) in deployment environment configs before restart.

---

## 4. Main DB, Git, Flags & Pilot Integrity Confirmation

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes (unchanged)
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** (unchanged)
  - `PRAGMA integrity_check`: **`[('ok',)]`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`** (`025` not applied)
  - Active `head_admin` rows: **`24`** (unmodified); `project_credentials` rows: **`18`** (unmodified)
- **Git State:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (`263` modified/untracked entries: pre-existing changes preserved + Stage 2A changes; zero Git history/config mutations).
- **Flags, Live Ports & Pilot Isolation:** `ENVIRONMENT=development`, `AI_MOCK_MODE=True`, `ALLOW_UNSAFE_HOST_EXECUTION=False`; live ports `8000: True`, `3000: True`, `8001: True`, `3001: True`; Pilot DB untouched ([pilot_live.db](file:///D:/Opportunity-Pilot/backend/pilot_live.db) `8,290,304` bytes, `LastWriteTime` `08-12-2026 14:51:59`).

**Stopped cleanly before any live DB write, admin account cleanup, credential migration, or deployment. Awaiting approval for SEC-015 Stage 2B.**
