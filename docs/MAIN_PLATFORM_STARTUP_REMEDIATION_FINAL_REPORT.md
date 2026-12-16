# Main Platform Startup Remediation — Final Report

**Date:** 2026-12-13  
**Repository:** `D:\Opportunity` ONLY (`D:\Opportunity-Pilot` untouched; ports `8001`/`3001` confirmed not listening)  
**Outcome:** **COMPLETE — Main Backend (`http://127.0.0.1:8000`) and Main Frontend (`http://127.0.0.1:3000`) Live & Verified**  

---

## 1. Root Causes and Fixes Applied

1. **`SECRET_KEY` Startup Failure (`backend/.env` + `app/config.py`):**
   - **Root Cause:** After `CREDENTIAL_SIGNING_KEY` (`64` chars, `38` distinct chars) was configured in `backend/.env` at `23:17:13`, importing `app.config.settings` still raised `pydantic_core._pydantic_core.ValidationError: Value error, SECRET_KEY cannot use a default, placeholder, or development fallback key.` because `SECRET_KEY` (`47` chars, `19` distinct chars) still held a legacy development default listed in `_KNOWN_INSECURE_EXACT_SECRETS` / `_KNOWN_INSECURE_SUBSTRINGS` in [config.py](file:///d:/Opportunity/backend/app/config.py#L14-L65).
   - **Fix:** Created a Git-ignored, NTFS ACL-restricted backup (`backend/.env.pre_secret_rotation_20261213_233210.bak`, verified matching `.gitignore:58:*.bak`), then generated a new `86`-character URL-safe cryptographically random `SECRET_KEY` via `secrets.token_urlsafe(64)`, preserving `CREDENTIAL_SIGNING_KEY` (`len=64`), default `CREDENTIAL_SIGNING_KEY_ID="k2026_cred_v2"`, `ENVIRONMENT` (`development`), `AI_MOCK_MODE=true`, and `ALLOW_UNSAFE_HOST_EXECUTION=False`. Confirmed keys remain independent (`keys_distinct = True`) and zero secret values were printed or committed.
   - **JWT Session Impact:** Rotating `SECRET_KEY` immediately invalidates any JWT tokens signed with the previous default key. Returning/active users cleanly re-authenticate on login (`/login`), and stale BFF session cookies are automatically cleared by [middleware.ts](file:///d:/Opportunity/frontend/src/middleware.ts) and [route.ts](file:///d:/Opportunity/frontend/src/app/api/backend/%5B...path%5D/route.ts).

2. **Next.js BFF `/api/backend/auth/signup` Resiliency (`500` Fix):**
   - **Root Cause:** Turbopack build-time inlining of `NEXT_PUBLIC_API_URL` in [bffServer.ts](file:///d:/Opportunity/frontend/src/lib/bffServer.ts) and unguarded `await fetch()` calls in [route.ts](file:///d:/Opportunity/frontend/src/app/api/backend/%5B...path%5D/route.ts) caused unhandled `ECONNREFUSED` exceptions (HTTP `500`) whenever the compiled server bundle used a different runtime backend URL or upstream was unreachable.
   - **Fix:** Updated `getApiBaseUrl()` in [bffServer.ts](file:///d:/Opportunity/frontend/src/lib/bffServer.ts#L13-L20) to resolve runtime server environment overrides (`BACKEND_INTERNAL_URL`, `BACKEND_API_URL`, `API_URL`) before `NEXT_PUBLIC_API_URL`, and added `fetchUpstreamSafe()` / `backendUnavailableResponse()` in [route.ts](file:///d:/Opportunity/frontend/src/app/api/backend/%5B...path%5D/route.ts#L48-L60) returning structured `502 Bad Gateway` JSON cleanly while preserving all CSRF (`x-requested-with: opportunityai-bff`), same-origin `Origin`, and `HttpOnly` cookie protections.

---

## 2. Historical `k1` Credential Compatibility Investigation

- **Live DB Inspection (`project_credentials`):** Read-only inspection of all **18** rows (`urn:uuid:cred-alice-1795011080` through `1795381183`, all `key_id = 'k1'`, issued and expired `2026-11-18..2026-11-22`) revealed that **every row** contains `canonical_payload = '{}'` and the 19-character literal placeholder `hmac_signature = 'sig_alice_proof_123'`.
- **Verification Logic Check:** [portfolio_verification_service.py](file:///d:/Opportunity/backend/app/services/portfolio_verification_service.py#L159-L226) enforces `_is_valid_hex_sha256_signature()` (`len == 64` and hex characters only). No cryptographic HMAC-SHA256 `k1` key ever signed these 18 placeholder seed rows, and in-memory comparison against historical Git HEAD keys (`len=47`, `len=55`, and historical defaults) matched `0/18` rows as expected.
- **Decision & Preservation:** No existing real HMAC-signed credential depends on `SECRET_KEY` or a retired `k1` secret. We preserved all 18 historical rows untouched in `opportunity.db`, preserved the newly configured `CREDENTIAL_SIGNING_KEY` and `CREDENTIAL_SIGNING_KEY_ID="k2026_cred_v2"`, and did **not** fabricate a fake `k1` entry in `CREDENTIAL_SIGNING_KEYS`.

---

## 3. Database Backup Verification & Alembic Migrations (`027` + `028`)

- **Pre-Migration Backups Verified:**
  1. Confirmed existing [opportunity.db.pre_028.bak](file:///d:/Opportunity/backend/backups/pre-activation-2026-12-13/opportunity.db.pre_028.bak): `100,335,616` bytes, `SHA-256 = 1F713301D9D19B2196DFB62EF8F208C654EE31F617EEE6761924FC33234F43C1`, `PRAGMA integrity_check = [('ok',)]`.
  2. Created fresh timestamped ACL-restricted backup `backend/backups/pre-activation-2026-12-13/opportunity.db.pre_mig_20261213_233210.bak`: `hash_match = True`, `SHA-256 = 1F713301D9D19B2196DFB62EF8F208C654EE31F617EEE6761924FC33234F43C1`, `PRAGMA integrity_check = [('ok',)]`.
  3. Restore procedure: stop `:8000` uvicorn daemon, copy `opportunity.db.pre_mig_20261213_233210.bak` over `backend/opportunity.db`, verify `SHA-256` & `PRAGMA integrity_check`.
- **Additive Migrations Reviewed & Applied (`026 -> 027 -> 028`):**
  - `027_batch_f_refresh_and_reset_tokens`: creates `refresh_tokens` and `password_reset_tokens` + indexes.
  - `028_student_admission_college_access`: adds `users.university_registration_number` (`nullable=True`) and `users.admission_status` (`server_default="APPROVED"`), creates `student_admission_applications`, `college_domain_access`, `college_learning_set_releases`.
  - Applied cleanly via `alembic upgrade head`.
- **Post-Migration Integrity & Preservation Verified:**
  - `alembic_version`: `[('028_student_admission_college_access',)]`
  - `PRAGMA integrity_check`: `[('ok',)]`
  - Preserved counts: **`124` users** (`college_admin: 3`, `head_admin: 24`, `hr: 20`, `hr_pending: 6`, `student: 71` — all `APPROVED`), **`45` colleges**, **`11` domains**, **`18` `project_credentials`** (zero synthetic test users added to live DB).

---

## 4. Live Platform Status & Verification Results

### Live Running Daemons
- **Main Backend:** `http://127.0.0.1:8000` (`uvicorn app.main:app --host 127.0.0.1 --port 8000`, daemon `task-1199`)
  - `GET /health` → `200` (`{"status":"ok"}`)
  - `GET /domains` → `200` (`11` domains)
  - `GET /docs` → `200`
  - `GET /openapi.json` → `200` (`9` admission/ranking endpoints verified present)
- **Main Frontend:** `http://127.0.0.1:3000` (`next start -p 3000 -H 127.0.0.1` with `BACKEND_API_URL=http://127.0.0.1:8000`, daemon `task-1200`)
  - `GET /login` → `200` (`has_csp=True`)
  - `GET /signup` → `200` (`has_csp=True`, `"University Registration Number"` verified rendered)
  - `GET /pending-approval`, `/admin`, `/college/dashboard` → `307` -> `/login?next=...` (`has_csp=True`)
  - Live `POST /api/backend/auth/signup` missing CSRF → `403 Forbidden`; bad `Origin` → `403 Forbidden`; valid CSRF + invalid payload → `422` (rejected prior to DB write)

### Test Suites & Build Verification
- **Backend Regression Suite:**
  `pytest tests/test_auth.py tests/test_portfolio_verification.py tests/test_security_batch11_sec015_stage1.py tests/test_security_remediation_batchE.py tests/test_security_remediation_batchF.py tests/test_security_remediation_batchB.py tests/test_student_admission_and_rankings.py tests/test_zero_paid_ai_compliance.py -q` → **`44 passed, 0 failed`** (`40.76s`).
- **Frontend Security & BFF Tests:**
  `node --test tests/sec010.test.mjs tests/sec013.test.mjs` → **`19 passed, 0 failed`**.
- **TypeScript & Production Build:**
  `npx tsc --noEmit` & `npm run build` (`Next.js 16.5.1`) → exited `0` (44 routes).
- **Isolated E2E Signup Verification (Disposable Upgraded DB on `:8019`/`:3019`, Cleaned Up Afterward):**
  `GET /health` -> `200`, `POST /auth/signup` -> `201` (`PENDING_APPROVAL`), `POST /api/backend/auth/signup` without CSRF -> `403`, with CSRF/Origin -> `201` (`PENDING_APPROVAL`), duplicate email -> `400`, ports closed (`False`), disposable DB deleted (`True`).

---

## 5. Remaining Notes

- Live `opportunity.db` remains cleanly at `124` existing user rows with zero synthetic test rows inserted.
- Separate security-audit programme (`Gates G3–G5` such as the `6` historical `hr_pending` test accounts, backup archival/encryption, and legal privacy text review) remains paused per explicit instruction until separately requested.
- `D:\Opportunity-Pilot` (`8001`/`3001`) was not touched or started.
