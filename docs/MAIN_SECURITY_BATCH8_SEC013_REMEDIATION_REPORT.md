# OpportunityAI Main — Security Batch 8: SEC-013 Remediation Report

**Finding Remediated:** `SEC-013` (Missing Security Headers, Permissive CORS & Unprotected Next.js Route Middleware)  
**Scope:** `D:\Opportunity` (Main workspace only; `SEC-014`–`SEC-016` intentionally untouched; migration `025` not applied; live services not restarted or deployed)  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`

---

## 1. Root Cause & Findings Addressed

1. **Permissive Production CORS & Unbounded Methods/Headers:**
   - [`Settings.cors_origins`](file:///D:/Opportunity/backend/app/config.py#L194) unconditionally appended loopback origins (`http://localhost:3000`, `127.0.0.1:3000`, `:3001`, `:3002`) even when `ENVIRONMENT` was set to `production`/`staging`, and did not strip `*` wildcard entries alongside `allow_credentials=True`.
   - [`CORSMiddleware`](file:///D:/Opportunity/backend/app/main.py#L110) in `backend/app/main.py` previously permitted wildcard `allow_methods=["*"]` and `allow_headers=["*"]`.
2. **Missing Backend CSP, HSTS & Permissions-Policy Headers:**
   - The backend HTTP header middleware only set `X-Content-Type-Options`, `X-Frame-Options`, and `Referrer-Policy`, omitting `Content-Security-Policy`, `Strict-Transport-Security`, and `Permissions-Policy`.
3. **Missing Frontend Security Headers & Server-Side Next.js Route Middleware:**
   - `frontend/next.config.mjs` lacked global security headers (`Content-Security-Policy`, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy`, `Permissions-Policy`) and left `X-Powered-By` enabled.
   - `frontend/src/middleware.ts` did not exist: Next.js route access checks ran only client-side inside page components (`useEffect`), serving protected route HTML payloads unauthenticated and relying exclusively on browser storage tokens for navigation gating.

---

## 2. Exact Files Changed

### Backend
- [`backend/app/config.py`](file:///D:/Opportunity/backend/app/config.py#L194-L227)
  - Hardened [`Settings.cors_origins`](file:///D:/Opportunity/backend/app/config.py#L194) to ignore any `*` entry, validate `http`/`https` schemes, and exclude `localhost`, `127.0.0.1`, and `::1` whenever `is_production_environment(self.ENVIRONMENT)` is `True` (returning explicit non-loopback origins or `[]`), while preserving local dev origins in non-production environments.
- [`backend/app/main.py`](file:///D:/Opportunity/backend/app/main.py#L64-L125)
  - Restricted `CORSMiddleware` to explicit `CORS_ALLOWED_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]` and `CORS_ALLOWED_HEADERS = ["Authorization", "Content-Type", "Accept"]` with `allow_credentials=True`.
  - Extracted [`apply_security_headers()`](file:///D:/Opportunity/backend/app/main.py#L91) invoked by `@app.middleware("http")` to set:
    - `X-Content-Type-Options: nosniff`
    - `X-Frame-Options: DENY`
    - `Referrer-Policy: strict-origin-when-cross-origin`
    - `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()`
    - `Content-Security-Policy`: `STRICT_API_CSP` (`default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'`) across API endpoints and production, and `DEV_DOCS_CSP` only on `/docs` and `/redoc` in non-production.
    - `Strict-Transport-Security: max-age=31536000; includeSubDomains` strictly in production/staging when HTTPS (`scheme == https` or `X-Forwarded-Proto: https`) or non-loopback production host is active; omitted in development and loopback HTTP.
- [`backend/tests/test_security_batch8_sec013.py`](file:///D:/Opportunity/backend/tests/test_security_batch8_sec013.py) *(new — 9 tests)*

### Frontend
- [`frontend/next.config.mjs`](file:///D:/Opportunity/frontend/next.config.mjs)
  - Disabled `X-Powered-By` (`poweredByHeader: false`) and added `async headers()` applying baseline `X-Content-Type-Options`, `X-Frame-Options`, `Referrer-Policy`, `Permissions-Policy`, and `Content-Security-Policy` on `/(.*)` (including `_next/static` assets), omitting `'unsafe-eval'` in `NODE_ENV === "production"`.
- [`frontend/src/lib/routeSecurity.ts`](file:///D:/Opportunity/frontend/src/lib/routeSecurity.ts) *(new)*
  - Added `SESSION_COOKIE_NAME = "opportunity_ai_session"`, [`buildFrontendSecurityHeaders()`](file:///D:/Opportunity/frontend/src/lib/routeSecurity.ts#L26), [`isPublicRoute()`](file:///D:/Opportunity/frontend/src/lib/routeSecurity.ts#L76), [`getAllowedRolesForPath()`](file:///D:/Opportunity/frontend/src/lib/routeSecurity.ts#L99), [`getMiddlewareHomeRoute()`](file:///D:/Opportunity/frontend/src/lib/routeSecurity.ts#L131), and [`evaluateRouteAccess()`](file:///D:/Opportunity/frontend/src/lib/routeSecurity.ts#L147).
  - Preserves public access for `/`, `/login`, `/signup`, `/privacy`, `/verify/*`, `/api/auth/session`, `/_next/*`, `/favicon.ico`, `/robots.txt`, and `/sitemap.xml`.
  - Enforces server-side RBAC: `/admin/shortlists*` allows `["head_admin", "college_admin"]`, other `/admin*` allow `["head_admin"]`, `/college*` allow `["college_admin", "head_admin"]`, `/hr/pending*` allow `["hr_pending", "hr", "head_admin"]`, `/hr*` allow `["hr", "head_admin"]`, `/dashboard*` allows `["student"]`, `/curriculum*` / `/today*` / `/portfolio*` allow `["student", "head_admin"]`, and enforces `must_change_password` redirection to `/change-password`.
- [`frontend/src/app/api/auth/session/route.ts`](file:///D:/Opportunity/frontend/src/app/api/auth/session/route.ts) *(new)*
  - Added Next.js Route Handler verifying submitted `access_token` against backend `GET ${API_BASE_URL}/auth/me` before issuing `HttpOnly; SameSite=Lax; Path=/` cookie `opportunity_ai_session` (`Secure` in production HTTPS), plus `DELETE` handler to clear the cookie.
- [`frontend/src/middleware.ts`](file:///D:/Opportunity/frontend/src/middleware.ts) *(new)*
  - Added Edge middleware applying [`buildFrontendSecurityHeaders()`](file:///D:/Opportunity/frontend/src/lib/routeSecurity.ts#L26) on all matched responses (both pass-through and redirects), validating `opportunity_ai_session` against backend `/auth/me` for protected routes, redirecting unauthenticated/invalid requests to `/login?next=...` while clearing stale cookies, and enforcing role/password-reset redirects via `evaluateRouteAccess()`.
- [`frontend/src/lib/auth.ts`](file:///D:/Opportunity/frontend/src/lib/auth.ts#L92-L128)
  - Added best-effort [`syncServerSession()`](file:///D:/Opportunity/frontend/src/lib/auth.ts#L92) and [`clearServerSession()`](file:///D:/Opportunity/frontend/src/lib/auth.ts#L105) (invoked from [`clearSession()`](file:///D:/Opportunity/frontend/src/lib/auth.ts#L116)).
- [`frontend/src/app/(auth)/login/page.tsx`](file:///D:/Opportunity/frontend/src/app/(auth)/login/page.tsx#L33-L35), [`frontend/src/app/(auth)/signup/page.tsx`](file:///D:/Opportunity/frontend/src/app/(auth)/signup/page.tsx#L86-L88), and [`frontend/src/app/change-password/page.tsx`](file:///D:/Opportunity/frontend/src/app/change-password/page.tsx#L43-L46)
  - Wired `await syncServerSession(...)` after token acquisition/rotation before role redirection so `middleware.ts` has a verified `HttpOnly` session cookie on subsequent route navigation.
- [`frontend/tests/sec013.test.mjs`](file:///D:/Opportunity/frontend/tests/sec013.test.mjs) *(new — 5 tests)*

---

## 3. Test Commands & Exact Results

### 1. Focused Backend SEC-013 Suite
- **Command:** `Set-Location 'D:\Opportunity\backend'; d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch8_sec013.py -vv -rs`
- **Result:** **`9 passed, 0 failed, 0 skipped`** (`1` third-party Starlette/httpx deprecation warning) in `1.47s`:
  - `test_production_cors_strips_wildcard_and_localhost` — PASSED
  - `test_production_cors_default_excludes_dev_loopback` — PASSED
  - `test_development_cors_preserves_local_frontend_origins` — PASSED
  - `test_cors_allowed_vs_disallowed_origin_and_preflight` — PASSED
  - `test_live_app_cors_allows_local_dev_and_blocks_evil_origin` — PASSED
  - `test_security_headers_present_on_success_and_error_responses` — PASSED
  - `test_csp_differentiates_dev_docs_from_production_endpoints` — PASSED
  - `test_hsts_absent_in_development_and_present_in_production_https` — PASSED
  - `test_auth_and_tenant_isolation_intact_with_security_headers` — PASSED

### 2. Combined Backend SEC-013 & Regression Suites
- **Command:** `Set-Location 'D:\Opportunity\backend'; d:\Opportunity\backend\.venv\Scripts\python.exe -m pytest tests/test_security_batch8_sec013.py tests/test_security_batch4_sec009.py tests/test_security_batch5_sec011.py tests/test_security_batch6_sec010.py tests/test_security_batch7_sec012.py tests/test_security_batch1.py tests/test_security_batch1a.py tests/test_roles_and_colleges.py tests/test_zero_paid_ai_compliance.py -q -rs`
- **Result:** **`193 passed, 0 failed, 0 skipped`** (`1` third-party Starlette/httpx deprecation warning) in `45.88s`.

### 3. Frontend Security & TypeScript Verification
- **Command:** `Set-Location 'D:\Opportunity\frontend'; node --test tests/sec010.test.mjs tests/sec013.test.mjs; npx tsc --noEmit`
- **Result:**
  - `node --test`: **`11 passed, 0 failed, 0 skipped`** (`6` from `tests/sec010.test.mjs` + `5` from `tests/sec013.test.mjs`) in `1091.74ms`.
  - `npx tsc --noEmit`: exited with code `0` (`0` TypeScript errors).
- **Production Frontend Build (`next build`):** **Intentionally skipped** because the live Next.js server is actively running on port `3000` serving `D:\Opportunity\frontend\.next`; running `next build` would overwrite live `.next` artifacts and disrupt the running application.

---

## 4. Remaining Limitations & Architectural Notes

1. **Cross-Origin API Bearer Token Compatibility:** Because the frontend (`localhost:3000`) and backend (`localhost:8000`) currently run on separate ports/origins, browser API calls via [`apiFetch`](file:///D:/Opportunity/frontend/src/lib/api.ts) continue to send `Authorization: Bearer <token>` from `sessionStorage`/`localStorage` alongside the `HttpOnly` `opportunity_ai_session` cookie used by Next.js server middleware. Full removal of client-readable tokens requires same-site reverse-proxy routing (`/api/*` under one origin) and backend cookie auth support.
2. **CSP `'unsafe-inline'` Script Directive:** Production frontend CSP uses `script-src 'self' 'unsafe-inline'` (removing `'unsafe-eval'`) to preserve Next.js hydration scripts without breaking static assets; nonce-based strict-dynamic CSP would require Next.js per-request nonce injection.
3. **Production Build Verification Pending Maintenance Window:** `npx tsc --noEmit` and Node Edge middleware/route tests passed, while a full `npm run build` was not executed to avoid overwriting `.next` under the live port `3000` process.
4. **In-Scope Boundary:** `SEC-014`, `SEC-015`, and `SEC-016` remain remediations for future approval and were not modified.

---

## 5. Main DB, Git, Environment & Pilot Isolation Verification

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes (unchanged; `LastWriteTime`: `08-12-2026 13:44:20`)
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** (unchanged)
  - `PRAGMA integrity_check`: **`ok`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`** (migration `025` not applied)
- **Git State:**
  - Branch: **`integration/phase1-phase2-mastery`**
  - HEAD: **`02fa0a1ec81c4631443a82fbafc91ead3b843f70`** (unchanged; all prior modifications and untracked files preserved)
- **Runtime Settings & Secrets:**
  - `.env` untouched; zero secrets printed or committed.
  - Confirmed `AI_MOCK_MODE=True`, `ALLOW_UNSAFE_HOST_EXECUTION=False`, `ENVIRONMENT=development`.
- **Services & Pilot Isolation:**
  - Ports observed open and untouched: `8000: True`, `3000: True`, `8001: True`, `3001: True`.
  - `D:\Opportunity-Pilot` workspace and DBs untouched (`D:\Opportunity-Pilot\backend\pilot_live.db` size `8,290,304` bytes, `LastWriteTime` `08-12-2026 14:51:59`; `D:\Opportunity-Pilot\backend\opportunity.db` `0` bytes, `24-11-2026 12:09:23`).
