# OpportunityAI Main — D5 (Session Architecture) Final Closure Report

**Date:** 2026-12-13  
**Workspace:** `D:\Opportunity` (Main only; `D:\Opportunity-Pilot` untouched)  
**Scope:** Replace remaining browser `sessionStorage` access tokens and user JSON persistence with a server-managed Next.js Back-End-for-Front-End (BFF) session architecture, without modifying live `opportunity.db`, `backend/.env`, signing keys, backups, or running `:8000`/`:3000` services.

---

## 1. Executive Summary

- **Code & Architecture Status:** **COMPLETE (Pre-Live).** Browser JavaScript can no longer read raw `access_token`, raw `refresh_token`, or persisted user/session blobs from `localStorage` or `sessionStorage`.
- **Live Activation Status:** **GATED ON OWNER APPROVAL (G1–G5).** Live `:3000` and `:8000` processes were intentionally left running on pre-remediation code, `backend/.env` (`SHA-256: 98C4115967C8C0FDEDAF6DBAFC821E6A05261ADD8E274F54F2C3DA6BC4809C2A`) was not edited (still has `ACCESS_TOKEN_EXPIRE_MINUTES=1440`), and `opportunity.db` was not migrated (still lacks `refresh_tokens`, `password_reset_tokens`, `user_token_states` from Alembic `027_batch_f_refresh_and_reset_tokens`).

---

## 2. Architecture Changes Implemented

### 2.1 Same-Origin Next.js BFF API Proxy (`frontend/src/app/api/backend/[...path]/route.ts`)
- Routes all browser API calls (`frontend/src/lib/api.ts` -> `/api/backend/...`) through Next.js on the same origin (`credentials: "same-origin"`).
- **CSRF & Origin Enforcement:** Every non-`GET`/`HEAD` request requires both the custom header `x-requested-with: opportunityai-bff` (`BFF_CSRF_HEADER` / `BFF_CSRF_VALUE` in `frontend/src/lib/bffServer.ts`) and strict `Origin` host match (`hasSameOrigin`), returning `403 Forbidden` otherwise.
- **Credential Isolation:**
  - `POST /api/backend/auth/login` forwards credentials upstream, sets `HttpOnly; SameSite=Strict` `opportunity_ai_session` (`SESSION_COOKIE_NAME`) and `opportunity_ai_refresh` (`REFRESH_COOKIE_NAME`) cookies via `setAuthCookies()`, and **strips `access_token` and `refresh_token`** from the JSON body returned to the browser (`{ authenticated: true, token_type: "bearer", role, must_change_password, college_id, expires_in }`).
  - `POST /api/backend/auth/refresh` reads `REFRESH_COOKIE_NAME` exclusively from the `HttpOnly` request cookie, rotates via backend `/auth/refresh` using `refreshWithBackend()`, and emits rotated `HttpOnly` cookies while returning metadata only.
  - `POST /api/backend/auth/change-password` attaches server-side `Bearer` token, updates cookies with rotated backend tokens if returned, and omits raw tokens from the JSON response.
  - `POST /api/backend/auth/logout` injects the `HttpOnly` `refresh_token` and server-side `Bearer` token upstream and always clears both auth cookies (`clearAuthCookies`).
- **Transparent Single-Flight Silent Refresh:** Standard proxied routes inject `Authorization: Bearer <access>` from `SESSION_COOKIE_NAME`; if the access cookie is missing or upstream returns `401` on a protected route, `refreshWithBackend()` executes a deduplicated single-flight rotation using `REFRESH_COOKIE_NAME`, retries the upstream request once, and sets rotated cookies on success (or clears cookies on failure).
- **Path Traversal Prevention:** `sanitizeBackendPath()` rejects empty segments, `.`, `..`, and `\`.

### 2.2 Server-Side SSR Hydration & Middleware (`frontend/src/middleware.ts`, `app/layout.tsx`, `components/SessionBoundary.tsx`)
- **`frontend/src/lib/routeSecurity.ts`:**
  - `buildRefreshCookieOptions()` now sets `path: "/"` so `middleware.ts`, `RootLayout`, `/api/auth/session`, and `/api/backend/[...path]` all receive `opportunity_ai_refresh`.
  - Both `SESSION_COOKIE_NAME` and `REFRESH_COOKIE_NAME` enforce `httpOnly: true`, `sameSite: "strict"`, and `secure: isProduction || isHttps`. Deletion (`maxAge: 0`) preserves identical attributes.
  - `isPublicRoute()` includes `/forgot-password`, `/reset-password`, and `/api/backend/`.
- **`frontend/src/middleware.ts`:**
  - Strips any client-supplied `x-bff-session-token` header on every incoming request before evaluating authentication.
  - On protected routes, if `SESSION_COOKIE_NAME` is missing or rejected by `/auth/me` and `REFRESH_COOKIE_NAME` is present, refreshes server-side via `refreshWithBackend()`, attaches rotated cookies to the response, and forwards the fresh access token in the internal `x-bff-session-token` request header for `RootLayout` SSR.
- **`frontend/src/app/layout.tsx` & `frontend/src/components/SessionBoundary.tsx`:**
  - Async `RootLayout` reads `x-bff-session-token` (or `SESSION_COOKIE_NAME`) via Next.js `cookies()`/`headers()`, resolves the non-credential `User` object via `fetchBackendMe()`, and passes `initialUser` to `<SessionBoundary>`.
  - `<SessionBoundary>` calls `purgeLegacyBrowserStorage()` and `hydrateSessionUser(initialUser)` synchronously before child components mount.

### 2.3 Elimination of Browser Token & User Storage (`frontend/src/lib/auth.ts` & Callers)
- `frontend/src/lib/auth.ts` stores `memoryUser` and `memoryAuthenticated` in module memory only; `getToken()` always returns `null` and `purgeLegacyBrowserStorage()` clears `opportunity_ai_token`, `opportunity_ai_user`, and `auth_token` from both `sessionStorage` and `localStorage`.
- `GET /api/auth/session` (`frontend/src/app/api/auth/session/route.ts`) resolves or refreshes server-side cookies and returns `{ authenticated, user }` without any tokens; `PUT /api/auth/session` likewise omits raw `access_token`/`refresh_token`.
- Updated UI callers (`Navbar.tsx`, `AgentDockButton.tsx`, `app/page.tsx`, `(auth)/login/page.tsx`, `(auth)/signup/page.tsx`, `change-password/page.tsx`) to use `isAuthenticated()` and `/api/backend/...` cookies rather than `getToken()` or `setToken()`.

---

## 3. Remaining Browser Storage Inventory (Post-Change Scan)

A scan across `frontend/src/**/*.{ts,tsx}` for `sessionStorage|localStorage` found **zero authentication tokens or user session records**:
1. `frontend/src/lib/auth.ts` (L11, L20, L25): `purgeLegacyBrowserStorage()` `removeItem()` cleanup calls only.
2. `frontend/src/lib/safePlaygroundEval.ts` (L45–46): Blocked-identifier security list rejecting `localStorage` / `sessionStorage` in student playground expressions.
3. `frontend/src/app/settings/page.tsx` (L57–59): Stores non-secret post-account-deletion banner message in `sessionStorage` (`deletion_notice`).
4. `frontend/src/components/curriculum/visualizers/packA/CodeTraceVisualizer.tsx` (L560–574): Stores non-credential student trace visualizer step progress in `localStorage`.
5. `frontend/src/lib/syllabusConcepts.ts` (L376): Static educational sample code string displayed inside lesson content (non-executed snippet).

---

## 4. Verification Summary & Activation Requirements

- **Verified Pre-Live Evidence:** `sec010.test.mjs` + `sec013.test.mjs` (`18/18` pass), `npx tsc --noEmit` (exit `0`), `npm run build` (`43/43` routes built), live `next start` smoke test on temporary `:3018` (`403` CSRF rejection, tokenless `GET /api/auth/session`, CSP nonces), and backend `pytest` (`306/306` pass). Exact details in [MAIN_D5_D12_REGRESSION_TEST_REPORT.md](file:///d:/Opportunity/docs/MAIN_D5_D12_REGRESSION_TEST_REPORT.md).
- **Live Activation Prerequisites (Require Explicit Owner Approval):**
  1. **G1 (`.env` & Keys):** Set strong distinct `SECRET_KEY` and `CREDENTIAL_SIGNING_KEY`, set `ACCESS_TOKEN_EXPIRE_MINUTES=15`, set `ENVIRONMENT=production` (for prod deployments), and verify `Settings` fail-closed startup.
  2. **G2 (Alembic Migration `027`):** Back up `opportunity.db`, run clone rehearsal, apply `alembic upgrade 027_batch_f_refresh_and_reset_tokens` (creates `refresh_tokens`, `password_reset_tokens`, `user_token_states`), and reconcile FK state.
  3. **Production Build/Restart & HTTPS:** Deploy rebuilt `frontend/.next` and restarted FastAPI backend under TLS (`HTTPS` ensures `Secure` cookie attribute in production).
