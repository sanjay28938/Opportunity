# OpportunityAI Main — Security Batch 8: SEC-013 Post-Remediation Browser Verification

**Scope:** Read-only post-remediation verification of `SEC-013` against `D:\Opportunity` using an isolated QA clone (`C:\Users\sanju\.gemini\antigravity\brain\dba80155-88b1-4ac2-8989-a6bba5ae8cc8\scratch\qa_sec013`).  
**Safety Compliance:** Zero source files modified in `D:\Opportunity`; zero edits to Main DB, Pilot DB, or live services (`8000`, `3000`, `8001`, `3001`); Git branch/HEAD unchanged; zero raw tokens, cookies, or passwords exposed.

---

## 1. Isolated QA Clone & Production Build

- **Clone Location:** `<ArtifactDir>\scratch\qa_sec013` (`backend` pointed strictly to isolated SQLite `qa_sec013.db` via `assert` check; `frontend` built with `.env.local` `NEXT_PUBLIC_API_URL=http://localhost:8013`).
- **QA Build (`next build` inside clone frontend only):** Exited `0` (`✓ Compiled successfully`, `39/39` static pages, `ƒ Middleware 27.9 kB`, `ƒ /api/auth/session 0 B`).
- **Ephemeral QA Ports:** Backend Uvicorn on `127.0.0.1:8013`, Next.js `next start` (`NODE_ENV=production`) on `127.0.0.1:3013` (both stopped cleanly after verification; final port scan confirms `8013: False`, `3013: False`).
- **Seeded QA Accounts (isolated DB only):** `qa_student@example.com`, `qa_temp_student@example.com` (`must_change_password=True`), `qa_cadmin@example.com` (`college_id=1`), `qa_headadmin@example.com`, plus signup verification account `qa_signup_student@example.com` under `QA-CAMPUS-1`.

---

## 2. Verification Results by Scenario

Real interactive Chromium checks were executed via the `browser` subagent across Part A (`http://127.0.0.1:3013`, `final_step_18.png`) and Part B (`http://localhost:3013`, `final_step_34.png`) with **0 browser console errors** and **0 failed network responses (>= 400)** reported across UI flows. Direct cookie attributes, tampered/revoked cookies, CORS preflights, error-status headers, and backend-only authorization enforcement were verified directly against live QA ports `3013`/`8013` via `verify_sec013_http.py` (because `webview_browser` sandboxes `page.evaluate`, `document.cookie`, and cookie APIs).

| # | Scenario | Status | Summary of Observed Behavior |
|---|---|---|---|
| **1** | Student login, refresh, navigation & logout | **PASS (with note)** | UI login as `qa_student@example.com` landed on `/dashboard`, survived full `page.reload()`, navigated `/curriculum` -> `/dashboard`, and logged out cleanly. `document.cookie` JS check was blocked by `webview_browser` sandbox, but live `/api/auth/session` `Set-Cookie` confirmed `HttpOnly; SameSite=lax`. |
| **2** | College-admin login & permitted routes | **PASS** | `qa_cadmin@example.com` landed on `/college/dashboard` ("QA Institute One · College Admin"), loaded `/admin/shortlists`, `/college/ideas`, and `/community` (`200`), and was redirected off head-admin `/admin/colleges` back to `/college/dashboard`. |
| **3** | Head-admin login & permitted routes | **PASS** | `qa_headadmin@example.com` landed on `/admin` and loaded `/admin/colleges`, `/admin/shortlists`, and `/admin/hr-approvals` (`200`), then logged out to `/login`. |
| **4** | Student attempting admin-only routes | **PARTIAL / FINDING #1** | On `127.0.0.1:3013`, visiting `/admin`, `/admin/colleges`, `/college/dashboard`, `/hr/dashboard` blocked all admin/college/HR portals, **but redirected to `http://localhost:3013/dashboard` instead of preserving `127.0.0.1`**, losing the host-only cookie and bouncing once to `/login`. When host matches `localhost:3013` (verified via HTTP with student cookie), `/admin/colleges` returns `307 Location: http://localhost:3013/dashboard`. |
| **5** | Unauthenticated access to protected routes | **PASS (with Finding #1 host note)** | Visiting `/dashboard`, `/admin`, `/admin/colleges`, `/college/dashboard`, `/hr/dashboard`, and `/curriculum` logged out redirected server-side (`307`) to `/login?next=%2F...` without exposing protected content. |
| **6** | Public routes remain accessible | **PASS** | `/`, `/login`, `/signup`, `/privacy`, and `/verify/test-cred-001` all loaded HTTP `200` cleanly without redirecting to `/login`. |
| **7** | Expired / invalid / revoked session behavior | **PASS (via HTTP check)** | `webview_browser` could not inject a tampered cookie due to sandbox limits. Direct HTTP check against `localhost:3013/dashboard` with `Cookie: opportunity_ai_session=tampered.invalid.jwt` and with a `/auth/logout`-revoked real JWT both returned `307 Location: http://localhost:3013/login?next=%2Fdashboard` and emitted `Max-Age=0; HttpOnly; SameSite=lax` cookie clearing. |
| **8** | Password-change-required redirection | **PASS** | `qa_temp_student@example.com` redirected on login to `/change-password`; direct navigation to `/dashboard` bounced back to `/change-password`; submitting the password change updated the token cookie, redirected to `/onboarding`, persisted across `page.reload()`, and logged out cleanly. |
| **9** | Student signup & session establishment | **PASS** | Registering `qa_signup_student@example.com` (`QA-CAMPUS-1` + consent) redirected to `/onboarding` and remained authenticated across full `page.reload()`. |
| **10** | Logout clears browser session & blocks future access | **PASS** | Navbar `Log Out` called backend `/auth/logout` + `DELETE /api/auth/session` (`200`, `Max-Age=0`), redirected to `/login`, and subsequent direct requests to `/dashboard` and `/curriculum` redirected back to `/login?next=...`. |
| **11** | Backend authorization cannot be bypassed by cookie or middleware | **PASS** | Sending `Cookie: opportunity_ai_session=<head_admin_jwt>` (without `Authorization: Bearer`) to `http://127.0.0.1:8013/auth/me` and `/admin/colleges` returned **`401`**. Sending student `Bearer` token to `/admin/colleges` returned **`403`**. |
| **12** | CORS, CSP & security headers (success + error responses) | **PASS** | Verified on live prod-built `3013` and backend `8013` across `200`, `307`, `401`, `403`, `404`, and `422` responses (details below). |

### Host-Verified Browser Screenshots
- Part A (`final_step_18.png`): `file:///C:/Users/sanju/.gemini/antigravity/brain/dba80155-88b1-4ac2-8989-a6bba5ae8cc8/browser_evidence/16c573e0-05b9-4951-a23a-680e05f81c70/final_step_18.png`
- Part B (`final_step_34.png`): `file:///C:/Users/sanju/.gemini/antigravity/brain/dba80155-88b1-4ac2-8989-a6bba5ae8cc8/browser_evidence/16c573e0-05b9-4951-a23a-680e05f81c70/final_step_34.png`

---

## 3. Cookie Attributes, Security Headers & Session-Sync Analysis

### Cookie Attributes Observed (`POST /api/auth/session` & `DELETE /api/auth/session`)
- **Production Next.js over loopback HTTP (`http://localhost:3013`):**
  `Set-Cookie: opportunity_ai_session=<REDACTED>; Path=/; Expires=...; Max-Age=86400; HttpOnly; SameSite=lax`
- **Production Next.js behind HTTPS proxy (`X-Forwarded-Proto: https`):**
  `Set-Cookie: opportunity_ai_session=<REDACTED>; Path=/; Expires=...; Max-Age=86400; Secure; HttpOnly; SameSite=lax`
- **Invalid Token Rejection (`POST /api/auth/session` with forged JWT):**
  HTTP **`401`**, `set_cookie_count=0` (no cookie issued).
- **Deletion (`DELETE /api/auth/session`):**
  HTTP **`200`**, `Path=/; Max-Age=0; HttpOnly; SameSite=lax`.

### Observed Security Headers & CORS (`3013` & `8013`)
- **Frontend (`next start`, `NODE_ENV=production`) on `200 /login`, `307 /dashboard`, `404 /nonexistent-sec013-auth-404`:**
  - `X-Content-Type-Options: nosniff`
  - `X-Frame-Options: DENY`
  - `Referrer-Policy: strict-origin-when-cross-origin`
  - `Permissions-Policy: camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()`
  - `Content-Security-Policy: default-src 'self'; script-src 'self' 'unsafe-inline'; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self' data:; connect-src 'self' http://localhost:8013 https:; frame-ancestors 'none'; base-uri 'self'; form-action 'self'; object-src 'none'` (`'unsafe-eval'` stripped in prod build)
  - `X-Powered-By`: absent
  - `Strict-Transport-Security`: absent on plain HTTP `localhost`; **`max-age=31536000; includeSubDomains`** when `X-Forwarded-Proto: https` and non-loopback `Host: app.opportunity.example`.
- **Backend (`8013`) on `200 /health`, `401 /auth/me`, `403 /admin/colleges`, `422 /auth/login`:**
  - Baseline headers (`nosniff`, `DENY`, `strict-origin-when-cross-origin`, `Permissions-Policy`) plus `Content-Security-Policy: default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'` on all four status codes.
  - `OPTIONS /auth/login` preflight allowed `Origin: http://localhost:3013` (`Access-Control-Allow-Credentials: true`, restricted methods `GET, POST, PUT, PATCH, DELETE, OPTIONS`) and omitted `Access-Control-Allow-Origin` for `Origin: https://evil.example`.

---

## 4. Issues Found During Verification (Reported Without Fixing)

### Finding 1 (Medium) — Middleware Redirect Origin Uses `request.url` Instead of Incoming Host/Forwarded Origin
- **Location:** [`frontend/src/middleware.ts`](file:///D:/Opportunity/frontend/src/middleware.ts#L71) (`new URL(decision.destination, request.url)`)
- **Observed Impact:** Requests sent to `http://127.0.0.1:3013/admin` returned `307 Location: http://localhost:3013/login?next=%2Fadmin` (or `http://localhost:3013/dashboard` when authenticated on `127.0.0.1`), switching hostname from `127.0.0.1` to `localhost`. Because `opportunity_ai_session` is host-only, switching hostname drops the cookie and triggers an unexpected `/login` bounce. Behind a production reverse proxy, `request.url` can similarly expose an internal bind host (`localhost:3000` / `127.0.0.1:3000`) instead of preserving `Host` / `X-Forwarded-Host` and `X-Forwarded-Proto`.

### Finding 2 (Medium) — Failed `/api/auth/session` Sync Silently Leaves an Authenticated-Looking Client Session
- **Location:** [`syncServerSession()`](file:///D:/Opportunity/frontend/src/lib/auth.ts#L92-L103), [`login/page.tsx`](file:///D:/Opportunity/frontend/src/app/(auth)/login/page.tsx#L33-L38), [`signup/page.tsx`](file:///D:/Opportunity/frontend/src/app/(auth)/signup/page.tsx#L86-L88), and [`change-password/page.tsx`](file:///D:/Opportunity/frontend/src/app/change-password/page.tsx#L43-L52)
- **Observed Mechanism:** `syncServerSession()` wraps `fetch("/api/auth/session")` in a silent `try { ... } catch {}` and does not inspect `!res.ok` or return a status boolean. Simultaneously, `login`, `signup`, and `change-password` call `setToken(...)` and `setUser(...)` regardless of whether `/api/auth/session` returned HTTP `401`/`500` or failed network connectivity. As a result, a failed session sync silently retains `sessionStorage`/`localStorage` credentials and renders authenticated client UI (`Navbar`) while `middleware.ts` lacks a verified server session cookie and bounces on hard navigation/refresh.

### Finding 3 (Minor) — Cookie Deletion Omits `secure: isProd && isHttps` Parity
- **Location:** [`middleware.ts`](file:///D:/Opportunity/frontend/src/middleware.ts#L77-L82) and [`api/auth/session/route.ts`](file:///D:/Opportunity/frontend/src/app/api/auth/session/route.ts#L53-L58)
- **Observed Mechanism:** Cookie creation sets `secure: isProd && isHttps`, whereas cookie expiration (`maxAge: 0`) omits `secure`. Matching `secure: isProd && isHttps` on deletion guarantees consistent cookie clearing across all strict HTTPS browser configurations.

---

## 5. Integrity & Isolation Verification

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes (unchanged)
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** (unchanged)
  - `PRAGMA integrity_check`: **`ok`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`**
- **Git State:**
  - Branch: **`integration/phase1-phase2-mastery`**
  - HEAD: **`02fa0a1ec81c4631443a82fbafc91ead3b843f70`**
  - Zero application source files modified during verification.
- **Live Ports & Pilot Isolation:**
  - Ports after cleanup: `8000: True`, `3000: True`, `8001: True`, `3001: True`, `8013: False`, `3013: False`.
  - Pilot DB untouched (`D:\Opportunity-Pilot\backend\pilot_live.db`, size `8,290,304` bytes, `LastWriteTime` `08-12-2026 14:51:59`).
