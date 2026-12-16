# OpportunityAI Main — D5 & D12 Regression Test & Integrity Report

**Date:** 2026-12-13  
**Workspace:** `D:\Opportunity` (`D:\Opportunity-Pilot` untouched)  
**Test Environment:** Isolated in-memory SQLite (`sqlite:///:memory:`), temporary auth throttle directory (`opp_sec_throttle_*`), `MockEmailTransport`, mocked BFF HTTP upstreams, and temporary non-live `next start` (`127.0.0.1:3018`, killed on completion). Live `backend/.env` and running `:8000`/`:3000` services were not modified or restarted.

---

## 1. Exact Test Runs & Observed Results

All checks below ran **after the final code edits** and passed with **zero failures and zero skipped assertions**:

| Check | Command | Outcome | Coverage Highlights |
|---|---|---|---|
| **Backend Focused D5/D12 + Auth + Isolation** | `cd d:\Opportunity\backend; .\venv\Scripts\pytest.exe tests/test_security_remediation_batchF.py tests/test_auth.py tests/test_roles_and_colleges.py -q` | **29 passed, 0 failed** (`20.67s`, `1` Starlette `httpx` deprecation warning) | Signup/login, D5 15-min TTL, rotating refresh tokens, replay family revocation, sibling-device isolation, logout revocation, expired JWT rejection preserving `college_id=1` isolation vs `college_id=99` & `/admin/colleges`, D12 reset success, invalid/expired/reused token rejection, unknown-email anti-enumeration, mock email outbox capture, prod token echo suppression (`ENVIRONMENT=production`), email delivery failure (`disabled`) anti-enumeration, password reset invalidating active access + refresh sessions. |
| **Full Backend Security & Compliance Suite** | `cd d:\Opportunity\backend; .\venv\Scripts\pytest.exe tests/test_auth.py tests/test_roles_and_colleges.py tests/test_security_batch1.py ... tests/test_security_remediation_batchI.py tests/test_zero_paid_ai_compliance.py -q` (all 24 security/auth/compliance test files) | **306 passed, 0 failed** (`120.03s`, `1` warning) | Re-verifies Batch A, B, C, E, F, I, SEC-001–SEC-015, RBAC, tenant isolation, sandbox fail-closed (`ALLOW_UNSAFE_HOST_EXECUTION=false`), and zero paid external AI (`test_zero_paid_ai_compliance.py`). |
| **Frontend Security Suite (`sec010` + `sec013`)** | `cd d:\Opportunity\frontend; node --test tests/sec010.test.mjs tests/sec013.test.mjs` | **18 passed, 0 failed** (`1343.83ms`) | URL sanitization & zero `Function()`/`eval()` sinks (tests 1–6); strict CSP/HSTS & RBAC/cookie handling (tests 7–15); per-request CSP nonces without `unsafe-inline` in `script-src` (test 16); `/api/backend` BFF token stripping, CSRF header+Origin rejection (`403`), HttpOnly cookie attachment, & single-flight silent refresh retry (test 17); `middleware.ts` stripping forged `x-bff-session-token` & silently refreshing expired `SESSION_COOKIE_NAME` cookies via `REFRESH_COOKIE_NAME` (test 18). |
| **Frontend TypeScript Check** | `cd d:\Opportunity\frontend; npx tsc --noEmit` | **Passed (exit `0`)** | Zero TypeScript errors across all new and updated BFF/page files (`bffServer.ts`, `/api/backend/[...path]/route.ts`, `SessionBoundary.tsx`, `layout.tsx`, `/forgot-password`, `/reset-password`). |
| **Frontend Production Build** | `cd d:\Opportunity\frontend; npm run build` | **Passed (`43/43` routes built cleanly)** | Next.js `16.5.1` Turbopack compiled in `5.2s`, TS finished in `17.9s`, generated `43/43` routes including `ƒ /`, `/forgot-password`, `/reset-password`, `/api/auth/session`, `/api/backend/[...path]`, and `ƒ Proxy (Middleware)`. |
| **Temporary Production Server Smoke Check** | `node ...\smoke_d5_d12.mjs` against `next start -p 3018 -H 127.0.0.1` (process terminated in `finally`; verified `127.0.0.1:3018` `TcpTestSucceeded: False`) | **All 7 checks passed (exit `0`)** | Verified HTTP `200` + per-request `'nonce-...'` CSP (no `'unsafe-inline'` in `script-src`) on `/login`, `/forgot-password`, `/reset-password`, `/reset-password?token=dummy_token_only`; HTTP `307 -> /login?next=%2Fdashboard` unauthenticated redirect; `GET /api/auth/session -> {"authenticated":false,"user":null}`; `POST /api/backend/auth/login` without `x-requested-with` returning `403`. |

---

## 2. Requested Scenario Coverage Matrix

| Scenario | Verified By | Observed Result |
|---|---|---|
| **Login & Signup** | `test_auth.py`, `test_roles_and_colleges.py`, `sec013.test.mjs` (#17) | Pass (`login` strips raw tokens from browser response & sets `HttpOnly` cookies; `signup` validates college & consent). |
| **Refresh & Refresh Replay** | `test_security_remediation_batchF.py`, `sec013.test.mjs` (#15, #17, #18) | Pass (rotation issues new token pair; replaying revoked token revokes entire token family; frontend single-flight refresh prevents false replay). |
| **Logout & Revocation** | `test_security_remediation_batchF.py`, `sec013.test.mjs` (#15) | Pass (`jti` revoked immediately; `all_sessions=True` bumps `token_version`; BFF clears both cookies). |
| **Expired Sessions** | `test_security_remediation_batchF.py` (`test_d5_expired_access_token_rejected_...`), `sec013.test.mjs` (#17, #18) | Pass (expired access JWT returns `401`; BFF proxy & `middleware.ts` refresh transparently if valid refresh cookie exists, else clear cookies & redirect). |
| **CSRF Attempts** | `sec013.test.mjs` (#10, #15, #17), `smoke_d5_d12.mjs` | Pass (`403` when `x-requested-with` / `x-session-*` header missing or `Origin` host mismatches). |
| **Cross-Role & Cross-College Isolation** | `test_roles_and_colleges.py`, `test_security_remediation_batchF.py` | Pass (`college_admin` for `college_id=1` retains `/college-admin/cohorts` + `/college-admin/my-college`, gets `403` on `/admin/colleges` & `college_id=99` student after refresh). |
| **Password Reset Success** | `test_security_remediation_batchF.py`, `/forgot-password` + `/reset-password` build/smoke | Pass (`request` -> `confirm` updates hash, clears `must_change_password`, authenticates new password). |
| **Invalid, Expired, & Reused Reset Tokens** | `test_security_remediation_batchF.py` | Pass (all rejected with `400`; weak passwords rejected `422`; second use of same token fails). |
| **Unknown Email Anti-Enumeration** | `test_security_remediation_batchF.py` | Pass (identical HTTP `200` status & detail string for known, unknown, inactive, and throttled emails). |
| **Email Transport Failure** | `test_security_remediation_batchF.py` (`EMAIL_TRANSPORT="disabled"`) | Pass (`EmailDeliveryError` caught internally; caller receives identical `200` generic response; zero enumeration). |
| **Session Invalidation After Password Reset** | `test_security_remediation_batchF.py` | Pass (prior access tokens rejected `401` via `token_version` bump; prior refresh tokens revoked). |

---

## 3. Environment, Live DB, and Safety Verification

- **`backend/.env` Integrity:** Unchanged (`SHA-256: 98C4115967C8C0FDEDAF6DBAFC821E6A05261ADD8E274F54F2C3DA6BC4809C2A`).
- **`backend/opportunity.db` Integrity & Forensic Hash Note:**
  - Read-only `PRAGMA integrity_check`: `('ok',)`, `95` tables intact (`100,335,616` bytes, `alembic_version = 026_agent_system`).
  - Current `opportunity.db` `SHA-256`: `274b019f26072f4d90c834c8cda436f0a13e7be66c10027e56444f3e9f843dd8` (`LastWriteTime: 2026-12-13 19:13:33 IST`).
  - Forensic read-only diff vs `opportunity_pre_master.db` confirms the delta from `a1d688c4...` (`14:04:40 IST`) to `274b019f...` (`19:13:33 IST`) came from **live `:8000` runtime activity before our tests ran** (`audit_logs` id=`150` `admin_login` for `user_id=5` `admin@opportunityai.com` at `13:39:16 UTC` = `19:09:16 IST`, `diagnostic_tests` id=`29` `completed_at` `13:38:02 UTC` = `19:08:02 IST`, and `revoked_tokens` id=`14` at `13:43:33 UTC` = `19:13:33 IST`). **Zero writes occurred during our full 306-test `pytest` run (`19:18:27`–`19:20:50 IST`, `LastWriteTime` unchanged at `19:13:33 IST`).**
- **Temporary Smoke Port Cleanup:** `127.0.0.1:3018` stopped cleanly (`TcpTestSucceeded: False`). Live `:8000` and `:3000` were never restarted or redeployed.
