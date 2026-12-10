# OpportunityAI Main — Security Batch 9: SEC-014 Remediation Report

**Finding Remediated:** `SEC-014` (In-Memory Login Brute-Force Limiter, Password Policy Inconsistency, Unhandled `SecurityViolationException`, and Raw Exception Leaks)  
**Scope:** `D:\Opportunity` (`SEC-014` only; `SEC-015`–`SEC-016` untouched; migration `025` not applied; live Main/Pilot databases & services untouched)  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`

---

## 1. Exact Changes Implemented

### A. Persistent Multi-Worker Login Throttling & Enumeration Resistance
- [`backend/app/services/rate_limit_service.py`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py) *(new)*
  - Replaced `auth.py`'s process-local unbounded `_login_failures` dict with a persistent, WAL-mode SQLite sliding-window limiter (`AUTH_THROTTLE_DB_PATH` defaulting to `BACKEND_DIR / ".auth_throttle.db"` — keeping `opportunity.db` schema untouched and requiring zero migrations or external/paid dependencies).
  - Enforces dual-scope SHA-256-hashed keys with `BEGIN IMMEDIATE` locking and `PRAGMA busy_timeout = 5000`:
    - `(client_ip, normalized_email)` pair scope (`MAX_LOGIN_FAILURES_PER_PAIR = 5` in `LOGIN_LOCKOUT_SECONDS = 300`): stops per-account brute force without allowing an attacker at one IP to lock out a legitimate user logging in from another IP.
    - `client_ip` aggregate scope (`MAX_LOGIN_FAILURES_PER_IP = 20` in `300s`): stops cross-account password spraying and email probing.
  - Enforces bounded storage (`MAX_THROTTLE_ROWS = 10000` + expired-window pruning on writes).
  - Safe client IP extraction (`extract_client_ip()`) ignores `X-Forwarded-For` spoofing unless `TRUST_PROXY_HEADERS=True`, and `normalize_email_identifier()` applies Unicode NFKC normalization + lowercasing + trimming.
- [`backend/app/config.py`](file:///D:/Opportunity/backend/app/config.py#L101-L197)
  - Added `TRUST_PROXY_HEADERS: bool = False`, `AUTH_THROTTLE_DB_PATH: str = ""`, and computed property `resolved_auth_throttle_db_path`.
- [`backend/app/api/auth.py`](file:///D:/Opportunity/backend/app/api/auth.py#L1-L97) & [`backend/app/services/auth_service.py`](file:///D:/Opportunity/backend/app/services/auth_service.py#L1-L246)
  - Removed `_login_failures` / `_check_and_record_login_failure()` from `auth.py` and wired `is_login_throttled` + `record_login_attempt` with `Retry-After: 300` (`429 Too Many Requests`).
  - Added constant-time `_DUMMY_BCRYPT_HASH` verification in `auth_service.authenticate_user()` when `user is None`, plus NFKC email normalization across `get_user_by_email`, `create_user`, `signup`, and `register_hr`. Inactive accounts return generic `401` on wrong password (returning `403` only after password verification matches).

### B. Consistent Password Policy
- [`backend/app/schemas/auth.py`](file:///D:/Opportunity/backend/app/schemas/auth.py#L4-L103)
  - Added shared `validate_password_policy()` (`min_length=8`, `max_length=100`, non-whitespace, rejects common weak/breached passwords) applied to `SignupRequest.password` and `ChangePasswordRequest.new_password`.
- [`backend/app/schemas/recruitment.py`](file:///D:/Opportunity/backend/app/schemas/recruitment.py#L5-L31) & [`backend/app/services/recruitment_service.py`](file:///D:/Opportunity/backend/app/services/recruitment_service.py#L50-L95)
  - Raised `HRRegisterRequest.password` from `min_length=6` to `min_length=8, max_length=100` with `validate_password_policy()`, enforced in `register_hr()` alongside `normalize_email_identifier()`, and applied in `auth_service.change_user_password()`.
- [`frontend/src/app/change-password/page.tsx`](file:///D:/Opportunity/frontend/src/app/change-password/page.tsx#L114-L135)
  - Added matching `maxLength={100}` validation to `change-password` inputs (matching `signup/page.tsx`'s existing `minLength={8}` and `maxLength={100}` for Student and HR tabs).

### C & D. `SecurityViolationException` HTTP Mapping & Safe Error Responses
- [`backend/app/main.py`](file:///D:/Opportunity/backend/app/main.py#L121-L138)
  - Added global `@app.exception_handler(SecurityViolationException)` returning HTTP `403` (`{"detail": "Operation rejected by workspace security policy."}`) with `apply_security_headers()` and protected server-side `logger.warning()`, preventing unhandled `500` responses anywhere in the API.
- [`backend/app/services/error_utils.py`](file:///D:/Opportunity/backend/app/services/error_utils.py) *(new)*
  - Added `safe_http_exception()` and `safe_validation_detail()` (scrubbing filesystem paths, SQL snippets, tracebacks, tokens, and multiline strings while preserving clean client-safe validation errors and logging diagnostics server-side).
- Sanitized all raw `detail=str(e)` / `detail=str(exc)` exception catches across:
  - [`activities.py`](file:///D:/Opportunity/backend/app/api/activities.py), [`badges.py`](file:///D:/Opportunity/backend/app/api/badges.py), [`checkpoints.py`](file:///D:/Opportunity/backend/app/api/checkpoints.py), [`college_intelligence.py`](file:///D:/Opportunity/backend/app/api/college_intelligence.py), [`community.py`](file:///D:/Opportunity/backend/app/api/community.py), [`plans.py`](file:///D:/Opportunity/backend/app/api/plans.py), [`portfolio.py`](file:///D:/Opportunity/backend/app/api/portfolio.py), [`projects.py`](file:///D:/Opportunity/backend/app/api/projects.py), [`subscriptions.py`](file:///D:/Opportunity/backend/app/api/subscriptions.py), [`talent.py`](file:///D:/Opportunity/backend/app/api/talent.py), [`understanding.py`](file:///D:/Opportunity/backend/app/api/understanding.py), [`curriculum.py`](file:///D:/Opportunity/backend/app/api/curriculum.py), and [`admin_syllabus.py`](file:///D:/Opportunity/backend/app/api/admin_syllabus.py).
  - Verified zero remaining `detail=str(...)` calls in `backend/app/api/*.py`.

### E. Test Fixture & Suite Updates
- [`backend/tests/conftest.py`](file:///D:/Opportunity/backend/tests/conftest.py)
  - Configured isolated per-session temporary `AUTH_THROTTLE_DB_PATH` (cleaned up on teardown so `.auth_throttle.db` is never written inside `D:\Opportunity\backend`) and per-test `reset_login_throttle_state()` in `client`.
- [`backend/tests/test_security_batch9_sec014.py`](file:///D:/Opportunity/backend/tests/test_security_batch9_sec014.py) *(new — 10 tests)*

---

## 2. Verification Test Results

1. **Focused SEC-014 Suite:**
   - Command: `Set-Location 'D:\Opportunity\backend'; d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch9_sec014.py -vv -rs`
   - Result: **`10 passed, 0 failed, 0 skipped`** (`1` third-party Starlette/httpx deprecation warning) in `17.02s`.
   - Covered: pair/IP rate limiting + NFKC/case normalization, anti-DoS lockout isolation across IPs, `X-Forwarded-For` anti-spoofing, per-IP spray throttle, post-window recovery, account enumeration resistance + dummy bcrypt verification, concurrent 2-subprocess multi-worker SQLite throttling, password policy across HR signup / student signup / password change, global `SecurityViolationException` `403` + headers, and zero raw internal `str(e)` leakage (`projects` & `portfolio`).
2. **SEC-009 through SEC-014 + Domain Regression Run:**
   - Command: `d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch9_sec014.py tests/test_auth.py tests/test_security_batch8_sec013.py tests/test_security_batch4_sec009.py tests/test_security_batch5_sec011.py tests/test_security_batch6_sec010.py tests/test_security_batch7_sec012.py tests/test_roles_and_colleges.py tests/test_recruitment_workflow.py tests/test_hints.py tests/test_curriculum_engine_phase2.py tests/test_security_batch1.py tests/test_security_batch1a.py tests/test_zero_paid_ai_compliance.py -q -rs`
   - Result: **`232 passed, 0 failed, 0 skipped`** (`1` deprecation warning) in `67.07s`.
   - *Note on legacy `tests/test_part_a_portals.py`:* When run alongside the suite earlier, `2` pre-existing assertions (`test_college_admin_provisioning_and_forced_password_gate:152` and `test_deactivated_admin_cannot_login_or_call_api:207`) failed expecting `200`/`403` from pre-password-change/pre-deactivation JWTs, which SEC-009 (Batch 4) intentionally invalidated to return `401`. No SEC-014 regressions occurred.
3. **Frontend Tests & TypeScript Check:**
   - Command: `Set-Location 'D:\Opportunity\frontend'; node --test tests/sec010.test.mjs tests/sec013.test.mjs; if ($LASTEXITCODE -eq 0) { npx tsc --noEmit }`
   - Result: **`14 passed, 0 failed, 0 skipped`** in `769.80ms`; `npx tsc --noEmit` exited `0`.

---

## 3. Migration Status & Remaining Risks

- **Migration Status:** **No database migration required or applied.** Main DB remains at `alembic_version == [('022_add_profile_degree_duration_and_semester',)]`; migration `025_auth_token_revocation.py` remains unapplied pending explicit approval.
- **Remaining Considerations:**
  1. **Multi-Host Horizontal Scaling:** The SQLite throttle file (`AUTH_THROTTLE_DB_PATH`) supports multiple local Uvicorn workers on a single host; multi-host deployments behind load balancers would require configuring `TRUST_PROXY_HEADERS=True` (with trusted proxy IP filtering) and migrating throttle storage to a shared network store (e.g., Redis) if scaled across multiple nodes.
  2. **Legacy Duplicate-Signup Message:** `POST /auth/signup` preserves HTTP `400` (`"A user with this email address already exists"`) for compatibility with existing test `tests/test_auth.py:37` (`test_signup_duplicate_email_fails`) and current signup UX expectations.
  3. **Production Password Breach List:** `validate_password_policy()` checks a built-in set of common weak passwords without external network APIs (HaveIBeenPwned), preserving strict offline/zero-paid-API requirements.
  4. **In-Scope Boundary:** `SEC-015` and `SEC-016` were not started.

---

## 4. Main DB, Git, Environment & Pilot Isolation Verification

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes (unchanged)
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** (unchanged)
  - `PRAGMA integrity_check`: **`ok`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`**
  - `THROTTLE_IN_REPO` (`backend\.auth_throttle.db`): **`False`**
- **Git State:**
  - Branch: **`integration/phase1-phase2-mastery`**
  - HEAD: **`02fa0a1ec81c4631443a82fbafc91ead3b843f70`** (unchanged; all prior modifications and untracked files preserved)
- **Runtime Settings & Pilot Isolation:**
  - `AI_MOCK_MODE=True`, `ALLOW_UNSAFE_HOST_EXECUTION=False`; `.env` untouched; zero secrets exposed.
  - Ports untouched: `8000: True`, `3000: True`, `8001: True`, `3001: True`.
  - Pilot DB untouched ([pilot_live.db](file:///D:/Opportunity-Pilot/backend/pilot_live.db) size `8,290,304` bytes, `LastWriteTime` `08-12-2026 14:51:59`).
