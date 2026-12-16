# Main OpportunityAI — Login & Session 403 Diagnostic Report

**Date:** 2026-12-14  
**Scope:** `D:\Opportunity` ONLY (`D:\Opportunity-Pilot` untouched)  
**Outcome:** **ROOT CAUSE IDENTIFIED & FIXED — Verified Across Isolated End-to-End Login, Live `:3000`/`:8000` Daemons, Security Tests, TypeScript & Production Build**  

---

## 1. Root Cause Analysis

Both `403 {"detail":"Forbidden"}` responses (`POST/PUT/DELETE /api/auth/session` and `POST /api/backend/auth/login`) originated in **`hasSameOrigin()`** inside [frontend/src/lib/bffServer.ts](file:///d:/Opportunity/frontend/src/lib/bffServer.ts):

```ts
// Before fix:
export function hasSameOrigin(request: NextRequest): boolean {
  const origin = request.headers.get("origin");
  if (!origin) return false;
  try {
    return new URL(origin).host === new URL(request.url).host;
  } catch {
    return false;
  }
}
```

### Exact Reproduction Evidence (Before Fix)
When Next.js starts bound to IPv4 loopback (`next start -p 3000 -H 127.0.0.1`), `request.url` inside Route Handlers resolves with authority `127.0.0.1:3000`, whereas a user navigating in the browser to `http://localhost:3000/login` sends `Host: localhost:3000` and `Origin: http://localhost:3000`. Comparing `new URL(origin).host === new URL(request.url).host` evaluated `"localhost:3000" === "127.0.0.1:3000"` (`false`):

- `GET http://localhost:3000/api/auth/session` -> `200 {"authenticated":false,"user":null}` *(does not call `hasSameOrigin`)*
- `POST http://localhost:3000/api/auth/session` (`Origin: http://localhost:3000`, `x-session-bootstrap: 1`) -> **`403 {"detail":"Forbidden"}`**
- `POST http://localhost:3000/api/backend/auth/login` (`Origin: http://localhost:3000`, `x-requested-with: opportunityai-bff`) -> **`403 {"detail":"Forbidden"}`**
- Meanwhile `POST http://127.0.0.1:3000/api/backend/auth/login` (`Origin: http://127.0.0.1:3000`) passed CSRF/origin and reached backend `:8000` (`401 {"detail":"Invalid email or password"}`).

Additionally, [middleware.ts](file:///d:/Opportunity/frontend/src/middleware.ts) still referenced build-time `NEXT_PUBLIC_API_URL || "http://localhost:8000"` directly instead of sharing `getApiBaseUrl()` from [bffServer.ts](file:///d:/Opportunity/frontend/src/lib/bffServer.ts). Note that `middleware.ts` did **not** reject `/api/auth/session` or `/api/backend/auth/login` (`isPublicRoute()` permits both).

*(Note: Cookie `SameSite=Strict; HttpOnly; Secure; Path=/` settings match W3C Secure Contexts on both `http://localhost:3000` and `http://127.0.0.1:3000` and are asserted by security suite `Finding 3`; `GET /api/auth/session` does not return `403` when logged out — it returns `200 {"authenticated":false,"user":null}`.)*

---

## 2. Minimal Security-Preserving Fixes Applied

1. **[frontend/src/lib/bffServer.ts](file:///d:/Opportunity/frontend/src/lib/bffServer.ts#L36-L81):**
   - Updated `hasSameOrigin(request: NextRequest)` to reuse [resolveTrustedRedirectOrigin()](file:///d:/Opportunity/frontend/src/lib/routeSecurity.ts#L314-L362) (the repository's existing anti-host-spoofing authority validator used in `middleware.ts`), validating `Origin` against the resolved trusted authority (`http://localhost:3000` when `Host: localhost:3000` on `-H 127.0.0.1`, or `http://127.0.0.1:3000` when `Host: 127.0.0.1:3000`).
   - Continues to reject missing `Origin`, cross-origin (`https://evil.example`), cross-port (`http://localhost:3001`), mismatched loopback pairs (`Host: localhost:3000` with `Origin: http://127.0.0.1:3000`), and forged `Host` / `X-Forwarded-Host` headers.
2. **[frontend/src/middleware.ts](file:///d:/Opportunity/frontend/src/middleware.ts#L2-L72):**
   - Reused `getApiBaseUrl()` from [bffServer.ts](file:///d:/Opportunity/frontend/src/lib/bffServer.ts) for `verifySessionCookie()` and `apiOrigin` CSP construction.
3. **[frontend/tests/sec013.test.mjs](file:///d:/Opportunity/frontend/tests/sec013.test.mjs#L1165-L1265):**
   - Added regression test verifying `hasSameOrigin`, `/api/backend/auth/login`, and `/api/auth/session` succeed for legitimate `http://localhost:3000` browser origins on a `127.0.0.1:3000`-bound server while rejecting spoofed, missing, mismatched, and cross-port origins with `403`.

---

## 3. Verification & Test Results

### Isolated End-to-End Login Test (`:8019` / `:3019`, Disposable DB Copy)
- `GET http://localhost:3019/api/auth/session` (logged out) -> `200 {"authenticated":false,"user":null}`
- `POST http://localhost:3019/api/backend/auth/login` (`Origin: https://evil.example`) -> **`403 {"detail":"Forbidden"}`**
- `POST http://localhost:3019/api/backend/auth/login` (missing `x-requested-with`) -> **`403 {"detail":"Forbidden"}`**
- `POST http://localhost:3019/api/backend/auth/login` (`Origin: http://localhost:3019`, `x-requested-with: opportunityai-bff`, valid test credentials in isolated DB copy) -> **`200`** (`role: "head_admin"`, `Set-Cookie` issued with `opportunity_ai_session` and `opportunity_ai_refresh`)
- Isolated servers closed cleanly and disposable DB deleted afterwards (`cleanup: {'8019': False, '3019': False, 'db_deleted': True}`).

### Live Server Re-Verification (`http://localhost:3000` & `http://127.0.0.1:3000` against `:8000`)
- `GET http://localhost:3000/login` & `http://127.0.0.1:3000/login` -> `200`
- `GET http://localhost:3000/api/auth/session` & `http://127.0.0.1:3000/api/auth/session` -> `200 {"authenticated":false,"user":null}`
- `POST http://localhost:3000/api/auth/session` (`Origin: http://localhost:3000`, `x-session-bootstrap: 1`, no token) -> **`400 {"detail":"Missing access token"}`** (previously `403`)
- `POST http://localhost:3000/api/auth/session` (`Origin: http://localhost:3000`, missing `x-session-bootstrap`) -> **`403 {"detail":"Forbidden"}`** (CSRF guard preserved)
- `POST http://localhost:3000/api/backend/auth/login` (`Origin: http://localhost:3000`, `x-requested-with: opportunityai-bff`, invalid password probe) -> **`401 {"detail":"Invalid email or password"}`** (previously `403`; confirms BFF passes origin+CSRF checks and reaches `:8000`)

### Security Tests & Build
- `node --test tests/sec010.test.mjs tests/sec013.test.mjs`: **`20 passed, 0 failed`**
- `npx tsc --noEmit`: exited `0`
- `npm run build` (`Next.js 16.5.1 Turbopack`): exited `0` across all 44 routes

### Live Data Safety Confirmation
- Live `backend/opportunity.db` was not modified by this diagnostic or fix (`125` user rows currently present, `PRAGMA integrity_check = [('ok',)]`); `backend/.env` was not modified; `D:\Opportunity-Pilot` was not touched.
