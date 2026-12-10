# OpportunityAI Main — Security Batch 9A (SEC-014A) Targeted Hardening Report

**Scope:** Targeted remediation of all four `WARNING` findings from [`MAIN_SECURITY_BATCH9_SEC014_INDEPENDENT_REVIEW.md`](file:///D:/Opportunity/docs/MAIN_SECURITY_BATCH9_SEC014_INDEPENDENT_REVIEW.md) (`D:\Opportunity` Main only; `SEC-015`–`SEC-016` untouched; migration `025` not applied; live services untouched).  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`

---

## 1. Warning Resolutions & Backward-Compatible Hashing Proposal

### Warning 1 (Scope A) — Throttle DB Protection & Hygiene — **RESOLVED**
- **Path Guard (`opportunity.db` / protected DBs / URIs / prod temp dirs):** Added `resolve_and_validate_throttle_db_path()` and `@model_validator validate_throttle_db_config` in [`backend/app/config.py`](file:///D:/Opportunity/backend/app/config.py#L66-L115), plus runtime handling in [`rate_limit_service._get_db_path()`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L121). Rejects `opportunity.db`, `opportunity.db.bak`, `pilot_live.db`, `qa_sec013.db`, `:memory:`, `file:`/`sqlite://` URIs, exact `DATABASE_URL` matches, and OS temp paths in `production`/`staging`.
- **Persistent Non-Public Location & Permissions:** Moved default `AUTH_THROTTLE_DB_PATH` to `BACKEND_DIR / ".runtime" / "auth_throttle.db"`, restricting directory (`0o700`) and DB/`-wal`/`-shm` files (`0o600`) on POSIX while keeping Windows compatibility (`os.name == "nt"` skipped cleanly).
- **`.gitignore` Coverage:** Added `*.db-wal`, `*.db-shm`, `*.sqlite3-wal`, `*.sqlite3-shm`, `.runtime/`, and `.auth_throttle.db*` to [`D:\Opportunity\.gitignore`](file:///D:/Opportunity/.gitignore#L33-L41). Live `.runtime/auth_throttle.db` is never touched during tests.

### Warning 2 (Scope B) — SQLite Atomicity, Eviction & Fail-Closed Error Mapping — **RESOLVED**
- **Atomic Concurrency Gate:** Replaced split check/record calls with atomic [`begin_login_attempt()`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L204) and [`complete_login_attempt()`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L261) inside [`auth.py:login()`](file:///D:/Opportunity/backend/app/api/auth.py#L62-L89). `begin_login_attempt()` checks thresholds and writes a tentative slot inside a single `BEGIN IMMEDIATE ... COMMIT` transaction **before** running bcrypt, preventing concurrent TOCTOU bursts. `complete_login_attempt(..., success=True)` deletes the pair record and removes only that successful login's tentative `attempt_ts` from the IP bucket so shared campus NAT logins do not trip the IP spray limit.
- **Eviction Protection:** Added `is_locked` column (`ALTER TABLE` auto-upgrade for existing throttle DBs) so [`_enforce_row_cap()`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L179-L201) evicts only expired rows first and unlocked noise (`is_locked = 0`) beyond `MAX_THROTTLE_ROWS = 10000`, never prematurely dropping active `is_locked = 1` protections; hitting `HARD_MAX_THROTTLE_ROWS = 20000` locked records fails closed via `ThrottleUnavailableError`.
- **Fail-Closed `503`:** [`rate_limit_service`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L40) wraps SQLite/I/O/path failures in `ThrottleUnavailableError`, and [`auth.py:login()`](file:///D:/Opportunity/backend/app/api/auth.py#L68-L74) returns HTTP **`503 Service Unavailable`** (`Retry-After: 60`) without allowing unthrottled bypass or leaking internal SQLite error text.

### Warning 3 (Scope C) — IP Canonicalization, IPv6 Grouping & Proxy Handling — **RESOLVED**
- **IP Canonicalization & Policy:** [`canonicalize_client_ip()`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L51-L72) parses with `ipaddress.ip_address()`, strips brackets/zone IDs, unwraps IPv4-mapped IPv6 addresses (`::ffff:x.x.x.x` -> `x.x.x.x`), keeps `::1` exact for IPv6 loopback, and groups **routable IPv6 addresses by canonical `/64` prefix** (e.g., `2001:db8:0:1::/64`) to block residential/cloud SLAAC host-bit rotation bypasses while isolating distinct `/64` allocations.
- **Trusted Proxy Extraction:** Preserved `TRUST_PROXY_HEADERS=False` by default ([`config.py:102`](file:///D:/Opportunity/backend/app/config.py#L102)). Added `TRUSTED_PROXY_IPS: str = "127.0.0.1,::1"`; when `TRUST_PROXY_HEADERS=True`, [`extract_client_ip()`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py#L100-L119) verifies the direct TCP peer is in `TRUSTED_PROXY_IPS` and walks `X-Forwarded-For` from **right to left**, picking the rightmost untrusted hop to defeat client-spoofed leftmost headers.

### Warning 4 (Scope D) — Password NFKC Normalization, 72-Byte Guard & Hashing Proposal — **RESOLVED**
- **NFKC & Whitespace Hardening:** [`validate_password_policy()`](file:///D:/Opportunity/backend/app/schemas/auth.py#L22-L35) computes `unicodedata.normalize("NFKC", password)` to reject fullwidth weak passwords (e.g., `"ｐａｓｓｗｏｒｄ"`) and Unicode whitespace-only inputs without altering user-supplied raw password characters.
- **No Silent Truncation & Legacy Compatibility:** [`validate_password_policy()`](file:///D:/Opportunity/backend/app/schemas/auth.py#L29-L30) rejects new signups/HR signups/password changes exceeding `72` UTF-8 bytes (`422 Unprocessable Entity`), matching updated `maxLength={72}` + UTF-8 `TextEncoder` checks in [`signup/page.tsx`](file:///D:/Opportunity/frontend/src/app/(auth)/signup/page.tsx) and [`change-password/page.tsx`](file:///D:/Opportunity/frontend/src/app/change-password/page.tsx). Meanwhile `LoginRequest` and `auth_service.verify_password()` (`[:72]`) remain untouched so existing legacy accounts in `opportunity.db` continue logging in seamlessly.
- **Proposed Backward-Compatible Hashing Upgrade (Deferred Until Approved):** To support >72-byte passwords cleanly in a future batch without invalidating any existing `$2b$` hashes:
  1. Prefix newly created hashes with `$bsha256$` computed as `bcrypt(base64.b64encode(hashlib.sha256(pw.encode("utf-8")).digest()))` (44 ASCII bytes, zero bcrypt truncation).
  2. In `verify_password(plain, stored_hash)`: branch on `stored_hash.startswith("$bsha256$")` (verify SHA-256 pre-hash) vs standard `$2b$`/`$2a$` (verify legacy direct bcrypt).
  3. On successful login with a legacy `$2b$` hash, transparently re-hash with `$bsha256$` if the DB session is writable (`must_migrate` or gradual login upgrade), keeping zero downtime and zero forced resets.

---

## 2. Files Changed

- [`D:\Opportunity\.gitignore`](file:///D:/Opportunity/.gitignore) — WAL/SHM/runtime throttle exclusions.
- [`backend/app/config.py`](file:///D:/Opportunity/backend/app/config.py) — `TRUSTED_PROXY_IPS`, `resolve_and_validate_throttle_db_path()`, `validate_throttle_db_config`, default `.runtime/auth_throttle.db`.
- [`backend/app/services/rate_limit_service.py`](file:///D:/Opportunity/backend/app/services/rate_limit_service.py) — `ThrottleUnavailableError`, canonical IP/IPv6 `/64`, rightmost-untrusted proxy extraction, POSIX `0o700`/`0o600`, atomic `begin_login_attempt`/`complete_login_attempt`, `is_locked` eviction protection.
- [`backend/app/api/auth.py`](file:///D:/Opportunity/backend/app/api/auth.py) — wired atomic `begin_login_attempt`/`complete_login_attempt` + fail-closed `503` handler.
- [`backend/app/schemas/auth.py`](file:///D:/Opportunity/backend/app/schemas/auth.py) — NFKC weak/whitespace check and explicit `<= 72` UTF-8 byte boundary.
- [`frontend/src/app/(auth)/signup/page.tsx`](file:///D:/Opportunity/frontend/src/app/(auth)/signup/page.tsx) & [`frontend/src/app/change-password/page.tsx`](file:///D:/Opportunity/frontend/src/app/change-password/page.tsx) — client-side `TextEncoder` 72-byte validation & `maxLength={72}`.
- [`backend/tests/test_security_batch9_sec014.py`](file:///D:/Opportunity/backend/tests/test_security_batch9_sec014.py) — added `TRUSTED_PROXY_IPS="testclient,127.0.0.1"` in the 2 XFF tests so `"testclient"` acts as an authorized proxy under hardened proxy validation.
- [`backend/tests/test_security_batch9a_sec014a.py`](file:///D:/Opportunity/backend/tests/test_security_batch9a_sec014a.py) *(new — 20 tests)*.

---

## 3. Verification Test Results (Post-Final Edit)

1. **Focused SEC-014A Suite:**
   - Command: `Set-Location 'D:\Opportunity\backend'; d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch9a_sec014a.py -vv -rs`
   - Result: **`20 passed, 0 failed, 0 skipped`** (`1` deprecation warning) in `22.37s`.
2. **Full SEC-009 through SEC-014A + Domain Regression Run (15 suites):**
   - Command: `d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch9a_sec014a.py tests/test_security_batch9_sec014.py tests/test_auth.py tests/test_security_batch8_sec013.py tests/test_security_batch4_sec009.py tests/test_security_batch5_sec011.py tests/test_security_batch6_sec010.py tests/test_security_batch7_sec012.py tests/test_roles_and_colleges.py tests/test_recruitment_workflow.py tests/test_hints.py tests/test_curriculum_engine_phase2.py tests/test_security_batch1.py tests/test_security_batch1a.py tests/test_zero_paid_ai_compliance.py -q -rs`
   - Result: **`252 passed, 0 failed, 0 skipped`** (`1` deprecation warning) in `104.29s`.
3. **Frontend Security Tests & TypeScript Check:**
   - Command: `Set-Location 'D:\Opportunity\frontend'; node --test tests/sec010.test.mjs tests/sec013.test.mjs; if ($LASTEXITCODE -eq 0) { npx tsc --noEmit }`
   - Result: **`14 passed, 0 failed, 0 skipped`** (`6` in `sec010.test.mjs` + `8` in `sec013.test.mjs`) in `1028.69ms`; `npx tsc --noEmit` exited `0`.

---

## 4. Remaining Risks & Deferrals

1. **Future `bcrypt-sha256` Hash Upgrade:** Currently deferred with a documented backward-compatible migration design above; 72-byte cap prevents silent truncation cleanly until that upgrade is explicitly approved.
2. **Single-Host Throttle Topology:** `.runtime/auth_throttle.db` shares state across all Uvicorn workers on one host; multi-host horizontal scaling would require a shared network store (e.g., Redis) and explicit `TRUSTED_PROXY_IPS` configuration.
3. **IPv6 `/64` Sharing Edge Case:** Carriers assigning users behind shared IPv6 CGNAT `/64` share the `/64` rate-limit bucket (pair limit still requires same email + `/64`, and successful logins release pair locks and roll back tentative IP slots).

---

## 5. Integrity Confirmation

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes (unchanged)
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** (unchanged)
  - `PRAGMA integrity_check`: **`ok`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`**
  - Live `.runtime/` & `.auth_throttle.db` absent (`False`)
- **Git State:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`
- **Flags, Live Ports & Pilot Isolation:** `AI_MOCK_MODE=True`, `ALLOW_UNSAFE_HOST_EXECUTION=False`; ports `8000: True`, `3000: True`, `8001: True`, `3001: True`; Pilot DB untouched ([pilot_live.db](file:///D:/Opportunity-Pilot/backend/pilot_live.db) `8,290,304` bytes, `LastWriteTime` `08-12-2026 14:51:59`).
