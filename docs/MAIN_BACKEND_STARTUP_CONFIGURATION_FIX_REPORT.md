# OpportunityAI Main — Backend Startup Configuration Report

**Date:** 2026-12-13  
**Scope:** `D:\Opportunity` ONLY (`D:\Opportunity-Pilot` untouched)  
**Outcome:** **BLOCKER REPORTED AT CONFIGURATION / ROTATION GATE (No secrets mutated, no live migrations run); BFF Signup 500 Bug Fixed & Verified in Isolated Environment**  

---

## 1. Root Cause Analysis

1. **Original Two-Part Error (`SECRET_KEY ...; CREDENTIAL_SIGNING_KEY must be configured.`):**
   - At `2026-12-13T23:17:13`, `backend/.env` (`480` bytes) was updated with a dedicated 64-character, high-entropy `CREDENTIAL_SIGNING_KEY` (`38` distinct characters, not in `_KNOWN_INSECURE_EXACT_SECRETS`, distinct from `SECRET_KEY`). That resolved `"CREDENTIAL_SIGNING_KEY must be configured."`
   - Importing `app.config.settings` (`D:\Opportunity\backend\venv\Scripts\python.exe -c "from app.config import settings"`) now raises **one** fail-closed validation error:
     ```
     pydantic_core._pydantic_core.ValidationError: 1 validation error for Settings
       Value error, SECRET_KEY cannot use a default, placeholder, or development fallback key.
     ```
   - Metadata inspection (without exposing any secret bytes) confirmed `backend/.env` still holds the 47-character (`19` distinct chars) legacy default `SECRET_KEY` matching `_KNOWN_INSECURE_EXACT_SECRETS` / `_KNOWN_INSECURE_SUBSTRINGS` in [config.py](file:///d:/Opportunity/backend/app/config.py#L14-L65), while `ENVIRONMENT` is unset (defaults to `development`, where lines `271-290` enforce `_validate_production_secret` on both `SECRET_KEY` and `CREDENTIAL_SIGNING_KEY`).

2. **Why Execution Stopped Before Editing `backend/.env`:**
   - The task instructions require simultaneously:
     1. *"Preserve the existing `SECRET_KEY` exactly."*
     2. *"Do not weaken or disable Pydantic validation."*
     3. *"Do not change `ENVIRONMENT` merely to bypass validation."*
     4. *"Do not rotate production keys."*
   - Those constraints are mutually incompatible while the preserved `SECRET_KEY` in `backend/.env` equals a blocked development default rejected by [config.py](file:///d:/Opportunity/backend/app/config.py#L271-L290). Consistent with the requirement to stop and report compatibility/rotation gates rather than weaken validation or rotate keys without authorization, `backend/.env` was left unmodified.

---

## 2. Files Inspected and Changed

### Inspected (No Secrets Printed or Logged)
- [backend/app/config.py](file:///d:/Opportunity/backend/app/config.py) (`Settings`, `_validate_production_secret`, `validate_production_secrets`, keyring helpers)
- `backend/.env` (key names, lengths, and entropy/denylist flags via in-memory check only; confirmed ignored by Git via `.gitignore:2:.env`)
- [backend/scripts/rotate_main_signing_keys.py](file:///d:/Opportunity/backend/scripts/rotate_main_signing_keys.py)
- [backend/app/api/portfolio.py](file:///d:/Opportunity/backend/app/api/portfolio.py) & [backend/app/services/portfolio_verification_service.py](file:///d:/Opportunity/backend/app/services/portfolio_verification_service.py)
- [backend/app/api/auth.py](file:///d:/Opportunity/backend/app/api/auth.py) & [backend/app/services/auth_service.py](file:///d:/Opportunity/backend/app/services/auth_service.py)
- [docs/SECURITY_REMEDIATION_OWNER_DECISION_REVIEW.md](file:///d:/Opportunity/docs/SECURITY_REMEDIATION_OWNER_DECISION_REVIEW.md), [docs/MAIN_PRE_LIVE_APPROVAL_GATE_REPORT.md](file:///d:/Opportunity/docs/MAIN_PRE_LIVE_APPROVAL_GATE_REPORT.md), [docs/MAIN_D5_FINAL_CLOSURE_REPORT.md](file:///d:/Opportunity/docs/MAIN_D5_FINAL_CLOSURE_REPORT.md)

### Changed (Frontend BFF Resiliency & Regression Coverage Only)
- [frontend/src/lib/bffServer.ts](file:///d:/Opportunity/frontend/src/lib/bffServer.ts): Updated `getApiBaseUrl()` to check server runtime environment variables (`BACKEND_INTERNAL_URL`, `BACKEND_API_URL`, `API_URL`) before build-time `NEXT_PUBLIC_API_URL`.
- [frontend/src/app/api/backend/[...path]/route.ts](file:///d:/Opportunity/frontend/src/app/api/backend/%5B...path%5D/route.ts): Wrapped upstream `fetch()` calls in `fetchUpstreamSafe()` + `backendUnavailableResponse()` so unreachable upstream errors return structured JSON `502 Bad Gateway` instead of uncaught HTTP `500` responses, while keeping CSRF (`x-requested-with`), `Origin`, and `HttpOnly` cookie protections unchanged.
- [frontend/tests/sec013.test.mjs](file:///d:/Opportunity/frontend/tests/sec013.test.mjs): Added BFF `POST /api/backend/auth/signup` regression assertions (`502` on upstream failure, `201` passthrough on success) and fixed `MockNextResponse` status forwarding for `new NextResponse(body, { status })`.

---

## 3. Configuration & Credential Compatibility Findings

1. **Git Ignore Verification:**
   - `git -C d:\Opportunity check-ignore -v backend/.env` -> `.gitignore:2:.env backend/.env` (ignored by Git).
2. **`CREDENTIAL_SIGNING_KEY` Status in `backend/.env`:**
   - Present (`len=64`, `distinct_chars=38`), passes length (`>=32`), distinct-char entropy (`>=10`), denylist checks, and is cryptographically independent of `SECRET_KEY`.
   - `CREDENTIAL_SIGNING_KEY_ID` (unset -> code defaults to `"k2026_cred_v2"`), `CREDENTIAL_SIGNING_KEYS` (unset), `CREDENTIAL_SIGNING_LEGACY_KEY` (unset), and `CHALLENGE_SIGNING_KEY` (unset -> HMAC-derived from `CREDENTIAL_SIGNING_KEY`).
3. **Compatibility Impact on Existing `project_credentials` (18 Rows):**
   - Live `opportunity.db` contains **18** `project_credentials` records (`urn:uuid:cred-alice-1795011080` through `1795381183`), all issued `2026-11-18..2026-11-22`, all carrying `key_id = 'k1'`, and **all 18 already expired**.
   - In `verify_project_credential()` ([portfolio_verification_service.py](file:///d:/Opportunity/backend/app/services/portfolio_verification_service.py#L186-L226)), verification enforces strict `key_id` matching (`CREDENTIAL_SIGNING_KEYS` / `CREDENTIAL_SIGNING_LEGACY_KEY`, never falling back to `SECRET_KEY`).
   - Because neither `CREDENTIAL_SIGNING_KEYS` nor `CREDENTIAL_SIGNING_LEGACY_KEY` is populated in `backend/.env`, verifying any of those 18 historical `k1` credentials against the new active key will return `HMAC_SIGNATURE_MISMATCH` unless the operator either supplies the retired `k1` key in `CREDENTIAL_SIGNING_KEYS` (Option R1 in `SECURITY_REMEDIATION_OWNER_DECISION_REVIEW.md`) or accepts hard-cut (`R1-hard`, given all 18 credentials are already expired).
4. **Live `opportunity.db` Schema Compatibility:**
   - `backend/opportunity.db` remains untouched (`SHA-256 = 1F713301D9D19B2196DFB62EF8F208C654EE31F617EEE6761924FC33234F43C1`, `PRAGMA integrity_check = [('ok',)]`, `124` users, `18` credentials, `alembic_version = [('026_agent_system',)]`).
   - Rebuilt backend endpoints (`/auth/signup`, `/auth/login`, `/auth/refresh`) require unapplied migrations `027_batch_f_refresh_and_reset_tokens` and `028_student_admission_college_access`. A verified pre-activation DB backup already exists at `d:\Opportunity\backend\backups\pre-activation-2026-12-13\opportunity.db.pre_028.bak`.

---

## 4. Verification & Signup 500 Diagnosis

### 4.1 Live Config Startup Check
- `D:\Opportunity\backend\venv\Scripts\python.exe -c "from app.config import settings"` -> Failed with expected fail-closed `ValidationError: SECRET_KEY cannot use a default, placeholder, or development fallback key.`

### 4.2 Isolated End-to-End Backend Startup & Frontend BFF Signup Verification
Tested in a completely isolated harness (`scratch\test_isolated_startup_and_signup.py`) using a disposable copy of `opportunity.db` upgraded to `028` and ephemeral in-memory `SECRET_KEY` + `CREDENTIAL_SIGNING_KEY` (`ENVIRONMENT=development`, `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False`) on `:8019` and rebuilt Next.js on `:3019` (both terminated and disposable DB deleted afterward):

- **Initial Run Finding (Fixed):** Before the BFF fix, `POST http://127.0.0.1:3019/api/backend/auth/signup` returned **HTTP 500** (`AggregateError [ECONNREFUSED]`) because Next.js build inlined `NEXT_PUBLIC_API_URL` and `route.ts` lacked error handling around `await fetch()`.
- **Post-Fix Run Results (Verified After Fix & Build):**
  - Disposable Alembic `upgrade head`: exit `0`
  - Isolated `uvicorn app.main:app` startup (`ENVIRONMENT=development`): **listening** on `:8019`
  - `GET http://127.0.0.1:8019/health`: `200` (`{"status": "ok"}`)
  - `GET http://127.0.0.1:8019/domains`: `200` (`11` domains)
  - `POST http://127.0.0.1:8019/auth/signup`: **`201 Created`** (`role=student`, `admission_status=PENDING_APPROVAL`)
  - `POST http://127.0.0.1:3019/api/backend/auth/signup` without CSRF/Origin: **`403 Forbidden`**
  - `POST http://127.0.0.1:3019/api/backend/auth/signup` with CSRF + same-origin: **`201 Created`** (`role=student`, `admission_status=PENDING_APPROVAL`)
  - `POST http://127.0.0.1:3019/api/backend/auth/signup` duplicate email: **`400 Bad Request`** (`"Registration could not be completed. Please verify your details and try again."`)
  - Port cleanup: `port_8019: False`, `port_3019: False`, `db_deleted: True`.

### 4.3 Automated Test Suites Executed
- **Auth, Config Validation & Key-Rotation Suite:**
  `pytest tests/test_auth.py tests/test_security_batch11_sec015_stage1.py tests/test_security_remediation_batchE.py tests/test_security_remediation_batchF.py -q` -> **`26 passed, 0 failed`** (`14.72s`).
- **Credential Signing & Config Security Suite:**
  `pytest tests/test_portfolio_verification.py tests/test_security_remediation_batchB.py tests/test_security_batch11_sec015_stage1.py tests/test_security_remediation_batchE.py -q` -> **`16 passed, 0 failed`** (`10.08s`).
- **Frontend BFF, CSRF, CSP & Route Security Suite (Post-Fix):**
  `cd d:\Opportunity\frontend && node --test tests/sec010.test.mjs tests/sec013.test.mjs` -> **`19 passed, 0 failed`**.
- **Frontend Production Build:**
  `npx tsc --noEmit` & `npm run build` (`Next.js 16.5.1 Turbopack`) -> **exited `0`** across all 44 routes. *(Note: `node --test tests/sec013.test.mjs` was re-run again after the `sec013.test.mjs` mock adjustment.)*

---

## 5. Remaining Owner Approvals Required Before Starting Live Backend (`:8000`)

To restore live `D:\Opportunity` (`:8000` backend + `:3000` frontend), explicit approval is required for:
1. **Replace/Rotate `SECRET_KEY` in `backend/.env` (`Gate G1 / D1`):** Generate a cryptographically random `SECRET_KEY` (invalidating pre-rotation JWT sessions; `CREDENTIAL_SIGNING_KEY` is already valid and distinct in `backend/.env`). Confirm whether `CREDENTIAL_SIGNING_KEY_ID` should remain default (`k2026_cred_v2`) and whether Option `R1` (add legacy `k1` secret to `CREDENTIAL_SIGNING_KEYS` / `CREDENTIAL_SIGNING_LEGACY_KEY` for the 18 expired credentials) or `R1-hard` applies.
2. **Apply Live Alembic Upgrade (`026 -> 027 -> 028`):** Approve running `alembic upgrade head` against backed-up `backend/opportunity.db` (`opportunity.db.pre_028.bak` verified).
3. **Restart Live Services (`:8000` & `:3000`):** Start updated Main backend on `127.0.0.1:8000` and restart Main frontend on `127.0.0.1:3000` with the rebuilt `.next` bundle.
