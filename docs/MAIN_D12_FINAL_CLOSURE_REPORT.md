# OpportunityAI Main — D12 (Password Reset & Email Transport) Final Closure Report

**Date:** 2026-12-13  
**Workspace:** `D:\Opportunity` (Main only; `D:\Opportunity-Pilot` untouched)  
**Scope:** Complete end-user `/forgot-password` and `/reset-password` UI pages and add a safe, zero-cost email transport abstraction (`mock` in dev/test, standard-library `smtplib` for self-hosted/free SMTP, `disabled` fail-closed), without sending real emails, modifying `opportunity.db` or `backend/.env`, or deploying live services.

---

## 1. Executive Summary

- **Code & Workflow Status:** **COMPLETE (Pre-Live).** End-to-end self-service password reset (`POST /auth/password-reset/request` -> `/forgot-password` -> email transport -> `/reset-password?token=...` -> `POST /auth/password-reset/confirm`) is implemented and verified in isolated tests and production build checks.
- **Live Activation Status:** **GATED ON OWNER APPROVAL & SMTP PROVISIONING.** No real emails were sent and no third-party paid email SDKs or credentials were introduced. Operational email delivery requires configuring approved free SMTP environment variables and completing G1/G2 (`alembic upgrade 027` + backend/frontend rebuild & restart).

---

## 2. Backend Email Transport & Token Controls

### 2.1 Email Transport Abstraction (`backend/app/services/email_service.py`)
- **`MockEmailTransport` (`EMAIL_TRANSPORT=mock`):** Stores `EmailMessageRecord(to_email, subject, body_text, reset_url)` in bounded in-memory `_MOCK_OUTBOX` (`maxlen=50`) for local development and tests. Rejects execution in `production`/`staging` (`is_production_environment`) with `EmailDeliveryError`. Never logs raw reset tokens or recipient addresses.
- **`SmtpEmailTransport` (`EMAIL_TRANSPORT=smtp`):** Uses Python standard-library `smtplib` (`SMTP` + `starttls(context=ssl.create_default_context())` or `SMTP_SSL` when `SMTP_USE_SSL=true`). Requires non-empty `SMTP_HOST` and `SMTP_FROM_EMAIL`; uses `SMTP_USERNAME` / `SMTP_PASSWORD` only when provided. Zero paid SDKs or external SaaS dependencies.
- **`DisabledEmailTransport` (`EMAIL_TRANSPORT=disabled`):** Raises `EmailDeliveryError` cleanly without making network connections.
- **`build_password_reset_url(raw_token)`:** Constructs `{APP_PUBLIC_URL}/reset-password?token=<urlencoded_token>`.
- **`is_token_response_echo_allowed()`:** Returns `False` unconditionally whenever `is_production_environment(settings.ENVIRONMENT)` is true, even if `PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV=true`. In non-prod, returns true only in `TEST_ENVIRONMENTS` or when `PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV=true`.

### 2.2 Router & Token Security Verification (`backend/app/api/auth.py`, `backend/app/services/auth_service.py`)
- **`POST /auth/password-reset/request`:**
  - Enforces fail-closed persistent IP+identifier throttling (`password-reset:<normalized_email>` -> `503` if throttle DB unavailable; silent `200` generic message if throttled to prevent enumeration).
  - Generates `secrets.token_urlsafe(48)` single-use token, stores only `SHA-256` hash in `password_reset_tokens` (`PasswordResetToken`), caps issuance at 3 active requests per hour per user, and enforces **30-minute expiry** (`PASSWORD_RESET_TOKEN_EXPIRE_MINUTES = 30`).
  - Catches `EmailDeliveryError` from `email_service.send_password_reset_email()` and still returns the identical `200` generic detail (`"If an account exists for that email, password reset instructions have been issued."`) so unknown emails and mail transport failures cannot be used for account enumeration.
- **`POST /auth/password-reset/confirm`:**
  - Enforces fail-closed confirmation throttling (`password-reset-confirm:anonymous` -> `429` / `503`).
  - Validates strong password policy (`8–72` UTF-8 bytes), checks non-expired unused token hash, sets `used_at`, clears `must_change_password`, updates bcrypt password hash, and calls `invalidate_user_tokens()` (bumping `UserTokenState.token_version` and revoking all `RefreshToken` rows across all active sessions).

---

## 3. Accessible Frontend Pages (`(auth)/forgot-password` & `(auth)/reset-password`)

- **Login Integration (`frontend/src/app/(auth)/login/page.tsx` & `AgentDockButton.tsx`):** Added `"Forgot password?"` link next to password label and added `/forgot-password`, `/reset-password` to `HIDDEN_ROUTES` and `isPublicRoute`.
- **`/forgot-password` (`frontend/src/app/(auth)/forgot-password/page.tsx`):**
  - Bright-only `Card`/`Input`/`Button`/`AlertBanner` UI with Lucide icons only (`KeyRound`, `Mail`, `CheckCircle2`, `ArrowRight`, `ArrowLeft`), zero native browser dialogs.
  - Submits through same-origin BFF `authApi.requestPasswordReset(email)` (`/api/backend/auth/password-reset/request`) and displays an enumeration-safe confirmation banner without persisting any email or token in web storage.
- **`/reset-password` (`frontend/src/app/(auth)/reset-password/page.tsx`):**
  - Wrapped in `<Suspense>` for Next.js App Router static/dynamic pre-rendering compatibility.
  - Reads `?token=` via `useSearchParams()` and immediately scrubs the query parameter from browser URL history via `window.history.replaceState({}, "", "/reset-password")`.
  - Renders masked `type="password"` inputs (`autoComplete="one-time-code"` and `autoComplete="new-password"`), enforces client-side length (`8–72` UTF-8 bytes) and confirmation match checks before submission, calls `authApi.confirmPasswordReset()`, calls `clearSession()`, clears form state, and directs the user to `/login`. Never writes reset tokens to `sessionStorage`, `localStorage`, or cookies.

---

## 4. Required Free SMTP Configuration (Non-Production / Production Reference)

All new variables are documented with empty/safe defaults in `backend/.env.example`. **Do not commit real passwords or copy test secrets to `.env`:**

| Variable | Dev/Test Default | Required for Free SMTP Activation | Notes |
|---|---|---|---|
| `EMAIL_TRANSPORT` | `mock` | `smtp` | Allowed values: `mock`, `smtp`, `disabled` (`mock` blocked in prod). |
| `APP_PUBLIC_URL` | `http://localhost:3000` | `https://<your-main-domain>` | Base URL used to build `/reset-password?token=...` links. |
| `SMTP_HOST` | `""` | `<campus-or-relay-smtp-host>` | e.g., internal Postfix/campus SMTP relay host (placeholder only). |
| `SMTP_PORT` | `587` | `587` (STARTTLS) or `465` (SSL) | Standard submission/SMTPS ports. |
| `SMTP_USE_TLS` | `true` | `true` (when using port `587`) | Uses `smtplib.SMTP.starttls()` with system CA verification. |
| `SMTP_USE_SSL` | `false` | `true` (only for port `465`) | Uses `smtplib.SMTP_SSL`. |
| `SMTP_USERNAME` | `""` | `<smtp-username-if-authenticated>` | Optional if relay uses mTLS/IP allowlist. |
| `SMTP_PASSWORD` | `""` | `<smtp-password-from-secret-store>` | Provisioned at deployment time only; never logged or committed. |
| `SMTP_FROM_EMAIL` | `""` | `<no-reply@your-domain>` | Validated sender header (`From:`). |
| `PASSWORD_RESET_TOKEN_EXPIRE_MINUTES` | `30` | `30` | Enforced server-side on `PasswordResetToken.expires_at`. |
| `PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV` | `false` | `false` | Strictly ignored (`False` forced) in `production`/`staging`. |

---

## 5. Remaining Gaps Before Live Activation

1. **Alembic Migration (`027_batch_f_refresh_and_reset_tokens`):** Live `opportunity.db` does not yet have `password_reset_tokens` (`alembic_version = 026_agent_system`). Must run under approved G2 maintenance window after backup + clone check.
2. **Real SMTP Relay Provisioning:** A real institutional/self-hosted SMTP relay host & credentials (or explicit interim continuation of admin-assisted `/change-password`) must be supplied during deployment window G1.
3. **Frontend & Backend Service Restart:** Live `:3000` must serve the newly built `/forgot-password` and `/reset-password` routes and live `:8000` must run updated `auth.py` + `email_service.py`.
