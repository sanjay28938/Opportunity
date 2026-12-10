# OpportunityAI Main — Security Batch 4: SEC-009 Remediation Report

**Finding Remediated:** `SEC-009` (Authentication & Secret Management)  
**Scope:** `D:\Opportunity` (Main workspace only; `SEC-010`–`SEC-016` intentionally untouched)  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  

---

## 1. Root Causes Identified

1. **Production `SECRET_KEY` Fallback Acceptance (`backend/app/config.py`):**
   - `Settings.SECRET_KEY` defaulted to `"dev_secret_key_opportunity_ai_2026_super_secure"` with no validation when `ENVIRONMENT` was set to `production`, `prod`, or `staging`.
2. **Shared JWT Signing and Credential/Challenge HMAC Key (`backend/app/api/portfolio.py`, `backend/app/services/understanding_service.py`):**
   - `portfolio.py` instantiated a module-local `Settings()` and passed `settings.SECRET_KEY` directly into `issue_project_credential` and `verify_project_credential`.
   - `understanding_service.py` (`generate_challenge_token` / `verify_challenge_token`) also signed spaced-review challenge HMACs with raw `settings.SECRET_KEY`.
3. **Missing Server-Enforced `/auth/logout` (`backend/app/api/auth.py`, `backend/app/api/deps.py`):**
   - Logout occurred exclusively in browser storage (`clearSession()` in `frontend/src/lib/auth.ts`), leaving logged-out Bearer JWTs valid until `exp` (`ACCESS_TOKEN_EXPIRE_MINUTES=1440`).
   - Although `deps.py` exempted `/auth/logout` under the forced password-change gate, no `/auth/logout` endpoint existed.
4. **No Token Invalidation After Password Changes (`backend/app/services/auth_service.py`, `backend/app/services/college_service.py`, `backend/app/api/deps.py`):**
   - JWTs lacked unique token identifiers (`jti`) and per-user version claims (`tv`), allowing pre-change JWTs (and pre-reset / pre-deactivation admin tokens) to remain accepted until natural expiry.

---

## 2. Files Changed

### Backend Source & Migration
- [`backend/app/config.py`](file:///D:/Opportunity/backend/app/config.py)
  - Added `CREDENTIAL_SIGNING_KEY` (independent non-prod default), `CREDENTIAL_SIGNING_KEY_ID` (default `"k2026_cred_v2"`), `CREDENTIAL_SIGNING_LEGACY_KEY` (empty by default), and `CHALLENGE_SIGNING_KEY` (optional dedicated challenge HMAC key).
  - Added `@model_validator(mode="after")` `validate_production_secrets()` rejecting missing, default/placeholder, short (`< 32` chars), low-entropy (`< 10` distinct chars), or shared (`CREDENTIAL_SIGNING_KEY == SECRET_KEY`, `CHALLENGE_SIGNING_KEY == SECRET_KEY`) keys when `ENVIRONMENT` is `production`, `prod`, or `staging` — without echoing secret values in error messages.
  - Added key accessors `get_credential_signing_key()`, `get_credential_legacy_signing_key()` (which refuses to reuse `SECRET_KEY`), and `get_challenge_signing_key()` (explicit key or HMAC-derived domain-separated subkey from `CREDENTIAL_SIGNING_KEY`).
- [`backend/app/models/auth_security.py`](file:///D:/Opportunity/backend/app/models/auth_security.py) *(new)*
  - Added `UserTokenState` (`user_token_states`: `user_id`, `token_version`, `updated_at`) and `RevokedToken` (`revoked_tokens`: `id`, `jti`, `user_id`, `expires_at`, `revoked_at`).
  - Kept existing `users` table columns untouched so live `opportunity.db` schema was not modified during remediation.
- [`backend/app/models/__init__.py`](file:///D:/Opportunity/backend/app/models/__init__.py)
  - Registered and exported `UserTokenState` and `RevokedToken`.
- [`backend/alembic/versions/025_auth_token_revocation.py`](file:///D:/Opportunity/backend/alembic/versions/025_auth_token_revocation.py) *(new, not executed against live DBs)*
  - Added Alembic revision `025_auth_token_revocation` (revising `024_practical_projects_and_student_portfolio`) to create `user_token_states` and `revoked_tokens` on target deployment databases after backup approval.
- [`backend/app/schemas/auth.py`](file:///D:/Opportunity/backend/app/schemas/auth.py)
  - Added `ChangePasswordResponse` (including rotated `access_token`) and `LogoutRequest` (`all_sessions: bool = False`, `extra="forbid"` to reject arbitrary target user/token fields).
- [`backend/app/services/auth_service.py`](file:///D:/Opportunity/backend/app/services/auth_service.py)
  - Updated `create_access_token()` to emit `jti`, `tv` (token version), and `typ="access"`.
  - Updated `decode_access_token()` to require `sub`, `exp`, `iat`, `jti`, and integer `tv >= 1`, and verify `typ == "access"`.
  - Added `get_user_token_version()`, `invalidate_user_tokens()`, `is_token_revoked()`, and `revoke_access_token()` (with expired-row cleanup using `synchronize_session=False`).
  - Updated `change_user_password()` to atomically increment `token_version` in the same transaction.
- [`backend/app/api/deps.py`](file:///D:/Opportunity/backend/app/api/deps.py)
  - Updated `get_current_user()` to reject explicitly revoked `jti` entries (`HTTP 401`) and mismatched/stale `tv` versions (`HTTP 401`).
- [`backend/app/api/auth.py`](file:///D:/Opportunity/backend/app/api/auth.py)
  - Updated `/auth/login` to bind the user's current `token_version` into issued JWTs.
  - Updated `/auth/change-password` to invalidate all prior tokens and return a fresh rotated `access_token` at the new `token_version`.
  - Implemented `POST /auth/logout` revoking the caller's presented `jti` (and optionally incrementing `current_user`'s `token_version` when `all_sessions=true`).
- [`backend/app/services/college_service.py`](file:///D:/Opportunity/backend/app/services/college_service.py)
  - Updated `reset_college_admin_password()` and deactivation in `toggle_college_admin_status(..., is_active=False)` to call `invalidate_user_tokens()`.
- [`backend/app/api/portfolio.py`](file:///D:/Opportunity/backend/app/api/portfolio.py) & [`backend/app/services/portfolio_verification_service.py`](file:///D:/Opportunity/backend/app/services/portfolio_verification_service.py)
  - Switched `portfolio.py` from local `Settings()` + `SECRET_KEY` to shared `settings.get_credential_signing_key()` / `CREDENTIAL_SIGNING_KEY_ID` (`k2026_cred_v2`) and optional `settings.get_credential_legacy_signing_key()` for legacy `k2026_primary`/`k1` verification fallback only.
  - Added consistent `"status"` key on `CREDENTIAL_NOT_FOUND` and `HMAC_SIGNATURE_MISMATCH` responses in `verify_project_credential()`.
- [`backend/app/services/understanding_service.py`](file:///D:/Opportunity/backend/app/services/understanding_service.py)
  - Switched spaced-review challenge token HMAC signing/verification to `settings.get_challenge_signing_key()`.

### Frontend Updates
- [`frontend/src/lib/api.ts`](file:///D:/Opportunity/frontend/src/lib/api.ts): Added `authApi.logout()` and typed optional `access_token` on `authApi.changePassword()`.
- [`frontend/src/app/change-password/page.tsx`](file:///D:/Opportunity/frontend/src/app/change-password/page.tsx): Updated password change handler to persist the rotated `access_token` before calling `authApi.getMe()`.
- [`frontend/src/components/Navbar.tsx`](file:///D:/Opportunity/frontend/src/components/Navbar.tsx), [`frontend/src/app/hr/dashboard/page.tsx`](file:///D:/Opportunity/frontend/src/app/hr/dashboard/page.tsx), and [`frontend/src/app/hr/pending/page.tsx`](file:///D:/Opportunity/frontend/src/app/hr/pending/page.tsx): Updated `handleLogout` to call `authApi.logout()` before clearing local session storage.

### Tests Updated / Added
- [`backend/tests/test_security_batch4_sec009.py`](file:///D:/Opportunity/backend/tests/test_security_batch4_sec009.py) *(new — 20 test cases)*
- [`backend/tests/test_phase3a_integrity.py`](file:///D:/Opportunity/backend/tests/test_phase3a_integrity.py): Updated `test_production_environment_strictly_blocks_unsafe_host_execution` to supply valid independent production test secrets now required by `SEC-009` validation.

---

## 3. Security Behavior: Before vs. After

| Area | Before (`SEC-009`) | After (`SEC-009`) |
|---|---|---|
| Production `SECRET_KEY` & credential key | `Settings(ENVIRONMENT="production")` accepted hardcoded dev fallback `SECRET_KEY` | Raises Pydantic `ValidationError` on missing, default/placeholder, `< 32`-char, low-entropy, or shared keys across `production`, `prod`, and `staging` |
| JWT vs. Credential HMAC keys | `portfolio.py` signed & verified `ProjectCredential` using JWT `SECRET_KEY` | Credentials use independent `CREDENTIAL_SIGNING_KEY` (`key_id="k2026_cred_v2"`); JWT `SECRET_KEY` cannot verify new credentials, and `CREDENTIAL_SIGNING_KEY` cannot sign Bearer JWTs |
| Challenge HMAC key | `understanding_service.py` signed recall challenges with raw JWT `SECRET_KEY` | Uses `get_challenge_signing_key()` (`CHALLENGE_SIGNING_KEY` or domain-separated subkey from `CREDENTIAL_SIGNING_KEY`) |
| Logout enforcement | No `/auth/logout` endpoint; browser cleared local storage while JWT stayed valid | `POST /auth/logout` persists caller's `jti` in `revoked_tokens`; subsequent use returns `401`; `extra="forbid"` prevents targeting other users |
| Password change / admin reset / deactivation | Pre-change and pre-reset JWTs stayed valid until expiry | Password change, admin reset, and admin deactivation increment `user_token_states.token_version`; older JWTs immediately fail with `401` |

---

## 4. Verification & Test Results

### Isolated Security & Regression Pytest Run
- **Command:** `d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch4_sec009.py tests/test_roles_and_colleges.py tests/test_portfolio_verification.py tests/test_phase3a_integrity.py tests/test_security_batch1.py tests/test_security_batch1a.py tests/test_security_batch2_sec002.py tests/test_security_batch3_sec008.py tests/test_zero_paid_ai_compliance.py -vv -rs`
- **Result:** **`84 passed, 0 failed, 0 skipped`** (`1` third-party Starlette/httpx deprecation warning) in `37.73s`:
  - `tests/test_security_batch4_sec009.py`: **`20 passed`**
  - `tests/test_roles_and_colleges.py`: **`8 passed`**
  - `tests/test_portfolio_verification.py`: **`6 passed`**
  - `tests/test_phase3a_integrity.py`: **`26 passed`**
  - `tests/test_security_batch1.py`: **`6 passed`**
  - `tests/test_security_batch1a.py`: **`5 passed`**
  - `tests/test_security_batch2_sec002.py`: **`4 passed`**
  - `tests/test_security_batch3_sec008.py`: **`6 passed`**
  - `tests/test_zero_paid_ai_compliance.py`: **`3 passed`**

### Frontend TypeScript Check
- **Command:** `cd D:\Opportunity\frontend; npx tsc --noEmit`
- **Result:** **Exited with code `0` (0 errors).**

---

## 5. Production Configuration & Migration Requirements (IMPORTANT)

Before deploying these changes to staging or production (or restarting live servers configured to enforce revocation):

1. **Configure Independent Secrets in Environment / Secret Manager:**
   - `SECRET_KEY`: cryptographically random string (`>= 32` chars, distinct from all defaults).
   - `CREDENTIAL_SIGNING_KEY`: independent cryptographically random string (`>= 32` chars, strictly distinct from `SECRET_KEY`).
   - `CREDENTIAL_SIGNING_LEGACY_KEY` *(optional, temporary migration only)*: if existing production `ProjectCredential` rows carry `key_id="k2026_primary"` signed with a pre-rotation key, configure that prior key explicitly as `CREDENTIAL_SIGNING_LEGACY_KEY` (never leave JWT `SECRET_KEY` as a long-term credential verification key; re-issue/rotate legacy credentials).
   - `CHALLENGE_SIGNING_KEY` *(optional)*: if set, must also be `>= 32` chars and distinct from `SECRET_KEY`.
2. **Database Schema Migration (`025_auth_token_revocation`):**
   - Run `alembic upgrade head` against backed-up target DBs during approved maintenance so `user_token_states` and `revoked_tokens` tables exist. **Live Main/Pilot DBs were intentionally NOT migrated during this session.**
3. **Compatibility / Existing Session Impact:**
   - Because `decode_access_token()` now requires `jti` and `tv` claims and `get_current_user()` queries `revoked_tokens` / `user_token_states`:
     - Any pre-SEC-009 JWTs issued without `jti` / `tv` will cleanly receive HTTP `401 Unauthorized` after deployment, requiring users to sign in again.
     - Existing running servers will require migration `025` applied before restarted processes handle `/auth/*` requests (missing `user_token_states` / `revoked_tokens` fails closed rather than silently bypassing revocation).

---

## 6. Database, Git & Pilot Isolation Integrity

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: `88,674,304` bytes *(unchanged)*
  - SHA-256: `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1` *(identical to preflight baseline)*
  - `PRAGMA integrity_check`: `ok`
  - `users` columns: unchanged (`['id', 'email', 'hashed_password', 'full_name', 'created_at', 'role', 'college_id', 'consent_given', 'consent_timestamp', 'must_change_password', 'is_active']`)
- **Git State:** Branch `integration/phase1-phase2-mastery`, HEAD `02fa0a1ec81c4631443a82fbafc91ead3b843f70` *(preserved)*; `.env` untouched; zero secrets printed or committed.
- **Pilot Workspace & Services:** `D:\Opportunity-Pilot`, its DB, and live ports (`8000`, `3000`, `8001`, `3001`) remained untouched.
- **Safety Flags:** `AI_MOCK_MODE=True` and `ALLOW_UNSAFE_HOST_EXECUTION=False` verified active.
