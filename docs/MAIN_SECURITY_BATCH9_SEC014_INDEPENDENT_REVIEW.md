# OpportunityAI Main — SEC-014 Independent Implementation Review

**Review Type:** Strictly read-only security architecture and code review (zero source, test, config, or DB edits performed)  
**Target:** `D:\Opportunity` (`SEC-014` remediation verified against [MAIN_SECURITY_BATCH9_SEC014_REMEDIATION_REPORT.md](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH9_SEC014_REMEDIATION_REPORT.md))  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`

---

## Executive Summary

| Risk Area | Classification | Key Determination |
|---|---|---|
| 1. Throttle Database Persistence | **WARNING** | Default `D:\Opportunity\backend\.auth_throttle.db` persists cleanly outside temp dirs and away from `opportunity.db`, with zero static mounts; lacks guard against operator misconfiguring `AUTH_THROTTLE_DB_PATH` to `opportunity.db`, explicit `0o600` POSIX permissions, and `.gitignore` coverage for `*.db-wal` / `*.db-shm`. |
| 2. SQLite Concurrency | **WARNING** | `BEGIN IMMEDIATE`, `WAL`, `busy_timeout=5000`, and cold-start retry work well, and DB errors fail closed cleanly (re-raising instead of silently disabling throttling). Minor concurrency/edge gaps remain: non-atomic check-bcrypt-record TOCTOU burst window, premature active-row eviction only if >10,000 keys/5m occur, and uncaught `sqlite3.Error` returning FastAPI `500` rather than `503`. |
| 3. Rate-Limit Correctness | **WARNING** | Trusted-proxy header gating (`TRUST_PROXY_HEADERS=False`), per-`(ip, email)` anti-DoS scoping, and NFKC email normalization are sound (**PASS** on IPv4), **but IPv6 variations (`/64` rotation, non-canonical hex forms, `::ffff:127.0.0.1` vs `127.0.0.1`) are hashed raw without `ipaddress` canonicalization/prefix grouping**, allowing IPv6 rate-limit bypass. Also multi-proxy `X-Forwarded-For` selects `split(",")[0]` when proxy headers are trusted. |
| 4. Password Policy | **WARNING** | Consistent `8`–`100` chars, whitespace-only rejection, and common-password blocking enforced authoritatively across student signup, HR signup, and password change without breaking legacy logins (**PASS**). Minor gaps: weak-password check lacks NFKC normalization before comparison and `auth_service.hash_password` truncates inputs at 72 UTF-8 bytes despite a 100-char limit. |
| 5. Error Sanitization | **PASS** | Zero remaining `detail=str(...)`, `traceback`, or `format_exc` client leaks across `backend/app/api/*.py`; global `SecurityViolationException` handler maps to HTTP `403` with security headers; intentional `400`/`403`/`404`/`422`/`503` behaviors intact; server logs omit passwords/tokens/secrets. |
| 6. Legacy Regression Failures | **PASS** *(Expected SEC-009 Behavior)* | Both `test_part_a_portals.py` failures (`L152` and `L207`) are caused by SEC-009 token invalidation (`token_version` bump in `change_user_password` and `toggle_college_admin_status` causing `deps.py` to return `401` on the stale JWT before checking role/status), NOT SEC-014 regressions. |

Overall: **0 FAILs**, **4 WARNINGs** (edge/hardening improvements, none breaking core SEC-014 intent), **2 PASSes**.

---

## Detailed Findings & File/Line Evidence

### 1. Throttle Database Persistence — **WARNING**
- **Effective Path (`PASS`):** [`backend/app/config.py:103,198-201`](file:///D:/Opportunity/backend/app/config.py#L198-L201) defines `AUTH_THROTTLE_DB_PATH: str = ""` and resolves defaults to `(BACKEND_DIR / ".auth_throttle.db").resolve()` (`D:\Opportunity\backend\.auth_throttle.db`), which is outside OS temp folders and persists across restarts. `.env` does not override `AUTH_THROTTLE_DB_PATH` (`False`), and `.auth_throttle.db` does not currently exist on disk (`EXISTS_ON_DISK: False`).
- **Multi-Worker & Static Exposure (`PASS`):** All Uvicorn workers on the same host share `BACKEND_DIR/.auth_throttle.db`; zero `StaticFiles` mounts or file-download handlers exist in [`backend/app/main.py`](file:///D:/Opportunity/backend/app/main.py).
- **Gaps Found (`WARNING`):**
  1. **No Guard Against Overwriting `opportunity.db`:** Neither [`config.py:198-201`](file:///D:/Opportunity/backend/app/config.py#L198-L201) nor [`rate_limit_service.py:51-54`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L51-L54) rejects a misconfigured `AUTH_THROTTLE_DB_PATH` that points to `settings.resolved_database_url`'s `opportunity.db` path (or into OS temp dirs in production).
  2. **WAL Sidecar Files Not Ignored in `.gitignore`:** [`D:\Opportunity\.gitignore`](file:///D:/Opportunity/.gitignore) ignores `*.db` and `*.sqlite3`, but omits `*.db-wal` and `*.db-shm` created by SQLite `PRAGMA journal_mode=WAL` ([`rate_limit_service.py:68`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L68)).
  3. **Default File Permissions:** [`_connect()`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L60-L62) uses default OS permissions instead of tightening file ACL/mode (e.g., `0o600` on POSIX).
  4. **Single-Host Assumption:** Multi-host container scaling without shared storage or Redis would split throttle state per host.

### 2. SQLite Concurrency — **WARNING**
- **Transaction & WAL Mechanics (`PASS`):** [`_connect()`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L60-L85) uses `sqlite3.connect(..., timeout=10.0, isolation_level=None)`, sets `PRAGMA busy_timeout = 5000`, initializes `WAL` + `synchronous=NORMAL` + schema once per resolved path with a 5-step retry loop on cold-start `OperationalError`, and wraps reads (`L142`) and writes (`L179`) in explicit `BEGIN IMMEDIATE ... COMMIT` transactions.
- **Lock / Disk-Full / I/O Fail-Safety (`PASS` with `WARNING`):** Exceptions inside `is_login_throttled()` (`L154-159`) and `record_login_attempt()` (`L209-214`) issue `ROLLBACK` and **re-raise** rather than swallowing errors and allowing unthrottled logins (**fail-closed**). However, [`auth.py:72-86`](file:///D:/Opportunity/backend/app/api/auth.py#L72-L86) does not catch `sqlite3.Error`, so a disk-full or lock failure triggers an unhandled `500` instead of a clean `503 Service Unavailable`.
- **Concurrency & Eviction Edge Gaps (`WARNING`):**
  1. **Check-Then-Record Burst Window:** [`auth.py:72-86`](file:///D:/Opportunity/backend/app/api/auth.py#L72-L86) checks `is_login_throttled()` in one SQLite transaction, runs bcrypt outside the lock (`auth_service.authenticate_user`), and then opens a second transaction for `record_login_attempt()`. Concurrent requests hitting simultaneously before the first batch finishes bcrypt can burst up to worker concurrency before the `5`-attempt threshold trips.
  2. **Premature Eviction Above `MAX_THROTTLE_ROWS` (`rate_limit_service.py:107-123`):** `_enforce_row_cap()` deletes expired rows (`updated_at < cutoff`) first, then deletes oldest active rows via `ORDER BY updated_at ASC LIMIT ?` if active keys exceed `10,000` within `300s`. Under a `>10,000`-key distributed spray inside a 5-minute window, active `(ip, email)` entries can be evicted early.

### 3. Rate-Limit Correctness — **WARNING**
- **Proxy Header Trust & Anti-Lockout (`PASS`):** `TRUST_PROXY_HEADERS` defaults to `False` ([`config.py:102`](file:///D:/Opportunity/backend/app/config.py#L102)), preventing unauthenticated `X-Forwarded-For` spoofing ([`rate_limit_service.py:39-48`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L39-L48)). Dual SHA-256 keys (`pair:<ip>:<email>` = `5/300s`, `ip:<ip>` = `20/300s`) prevent attacker-induced victim lockouts across distinct IPs while capping per-IP sprays.
- **IPv6 & Multi-Proxy Normalization Gaps (`WARNING`):**
  1. **IPv6 Variation Bypass (`rate_limit_service.py:36-48,101-104`):** `extract_client_ip()` only parses `first_hop` via `ipaddress.ip_address` for validation when `TRUST_PROXY_HEADERS=True`, and returns raw strings without canonical `.compressed` formatting (`direct_host.strip()[:64]`, or un-normalized `first_hop`). Consequently:
     - Variant textual forms (`2001:0db8::1` vs `2001:db8::1` vs `::ffff:198.51.100.1` vs `198.51.100.1`) hash to distinct bucket keys.
     - IPv6 clients holding standard `/64` SLAAC blocks can rotate interface IDs (`2001:db8:1:2::1`, `::2`, ...) to bypass both pair and per-IP caps.
  2. **Spoofable Leftmost `X-Forwarded-For` When Enabled (`rate_limit_service.py:42`):** When `TRUST_PROXY_HEADERS=True`, `forwarded_for.split(",")[0]` selects the leftmost client-supplied hop rather than configuring trusted proxy count / rightmost untrusted hop.

### 4. Password Policy — **WARNING**
- **Uniform Endpoint Enforcement & Legacy Safety (`PASS`):**
  - `POST /auth/signup` ([`schemas/auth.py:37-50`](file:///D:/Opportunity/backend/app/schemas/auth.py#L37-L50)), `POST /auth/change-password` ([`schemas/auth.py:92-99`](file:///D:/Opportunity/backend/app/schemas/auth.py#L92-L99), [`auth_service.py:213-219`](file:///D:/Opportunity/backend/app/services/auth_service.py#L213-L219)), and `POST /recruitment/hr-signup` ([`schemas/recruitment.py:13-25`](file:///D:/Opportunity/backend/app/schemas/recruitment.py#L13-L25), [`recruitment_service.py:70-76`](file:///D:/Opportunity/backend/app/services/recruitment_service.py#L70-L76)) all invoke `validate_password_policy()` enforcing `8`–`100` chars, rejecting whitespace-only (`not password.strip()`), and rejecting `_COMMON_WEAK_PASSWORDS`.
  - `LoginRequest.password` ([`schemas/auth.py:67`](file:///D:/Opportunity/backend/app/schemas/auth.py#L67)) keeps `min_length=1, max_length=100` so existing accounts are never locked out.
- **Unicode & Bcrypt Truncation Gaps (`WARNING`):**
  1. Weak-password comparison checks `password.strip().lower()` ([`schemas/auth.py:32`](file:///D:/Opportunity/backend/app/schemas/auth.py#L32)) without `unicodedata.normalize("NFKC", ...)`, and [`validate_password_policy()`](file:///D:/Opportunity/backend/app/schemas/auth.py#L21-L34) measures `len(password)` in Python code points while [`auth_service.hash_password()` / `verify_password()`](file:///D:/Opportunity/backend/app/services/auth_service.py#L18-L29) silently truncate at `[:72]` UTF-8 bytes (`max_length=100` chars > bcrypt's 72-byte limit).
  2. Internal temp password generator in [`college_service.py:181`](file:///D:/Opportunity/backend/app/services/college_service.py#L181) generates random tokens (`"Temp!" + secrets.token_urlsafe(8)`, ~16 chars) and forces `must_change_password=True` cleanly.

### 5. Error Sanitization — **PASS**
- **Router Scan Verification (`PASS`):** Full recursive scan of `D:\Opportunity\backend\app\api\*.py` found **0** remaining `detail=str(...)`, `traceback`, or `format_exc` client responses. The single explicit `status_code=500` in [`projects.py:230`](file:///D:/Opportunity/backend/app/api/projects.py#L230) returns the static message `"Referenced blob file missing from storage."`.
- **Exception Handling & Safe Server Logs (`PASS`):**
  - [`main.py:121-138`](file:///D:/Opportunity/backend/app/main.py#L121-L138) globally maps unhandled `SecurityViolationException` to HTTP `403` (`"Operation rejected by workspace security policy."`) with `apply_security_headers()`.
  - [`error_utils.py:18-45`](file:///D:/Opportunity/backend/app/services/error_utils.py#L18-L45) logs `{context} [{type(exc).__name__}]: {str(exc)[:300]}` server-side without logging user credentials, JWTs, or secrets, and returns static client strings (`safe_http_exception`) or path/SQL/stack-filtered validation messages (`safe_validation_detail`).
  - Intentional `400`/`403`/`404`/`422`/`503` responses (e.g., `plans.py:51-56` AI busy `503`, `curriculum.py` sequential hint `400`, `admin_syllabus.py` domain checks) remain preserved.

### 6. Legacy `test_part_a_portals.py` Failures — **PASS (Expected SEC-009 Behavior)**
Inspection of [`backend/tests/test_part_a_portals.py:142-209`](file:///D:/Opportunity/backend/tests/test_part_a_portals.py#L142-L209), [`backend/app/api/deps.py:50-77`](file:///D:/Opportunity/backend/app/api/deps.py#L50-L77), [`backend/app/services/auth_service.py:217`](file:///D:/Opportunity/backend/app/services/auth_service.py#L217), and [`backend/app/services/college_service.py:197-198`](file:///D:/Opportunity/backend/app/services/college_service.py#L197-L198) confirms both failures are **intentional SEC-009 token invalidation**, not regressions:
1. **`test_college_admin_provisioning_and_forced_password_gate` (`test_part_a_portals.py:152`):** `POST /auth/change-password` invokes `invalidate_user_tokens()`, incrementing `UserTokenState.token_version` and issuing `fresh_token`. Line 151 then reuses the **pre-change** `admin_headers` JWT on `GET /auth/me`. [`deps.py:65-71`](file:///D:/Opportunity/backend/app/api/deps.py#L65-L71) properly rejects the invalidated `tv` claim with HTTP `401` (`"Token has been invalidated"`), whereas the pre-SEC-009 test asserted `200`.
2. **`test_deactivated_admin_cannot_login_or_call_api` (`test_part_a_portals.py:207`):** `PATCH /admin/colleges/admins/{id}/status` with `is_active=false` invokes `invalidate_user_tokens()` at [`college_service.py:197-198`](file:///D:/Opportunity/backend/app/services/college_service.py#L197-L198). Line 206 then reuses the **pre-deactivation** `admin_headers` JWT on `GET /college-admin/my-college`. Because `deps.py` validates `token_version` (`L65-71`) before checking `user.is_active` (`L73-77`), it rejects the invalidated token immediately with HTTP `401` rather than the pre-SEC-009 `403`.

---

## Final Read-Only Integrity Check

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes (unchanged)
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** (unchanged)
  - `PRAGMA integrity_check` (`?mode=ro`): **`ok`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`** (migration `025` not applied)
  - Workspace `.auth_throttle.db` exists: **`False`**
- **Git State:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (zero source/test modifications)
- **Live Ports & Pilot Isolation:** Ports `8000: True`, `3000: True`, `8001: True`, `3001: True`; Pilot DB untouched ([pilot_live.db](file:///D:/Opportunity-Pilot/backend/pilot_live.db) `8,290,304` bytes, `LastWriteTime` `08-12-2026 14:51:59`).
