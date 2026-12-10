# OpportunityAI Main — Production Security Deployment Guide (`SEC-008`, `SEC-009`, `SEC-013`, `SEC-015`)

> **Important:** Keep local development `.env` at `ENVIRONMENT=development` and never commit real secrets to source control. Inject production secrets strictly through your deployment secret manager or host-only environment configuration.

---

## 1. Required Production Environment Variables (`SEC-009` / `SEC-013`)

`Settings` (`backend/app/config.py`) enforces fail-closed startup validation when `ENVIRONMENT` is `"production"`, `"prod"`, or `"staging"`. Configure distinct, cryptographically random values (`>= 32` characters, `>= 10` distinct characters):

| Variable | Requirement | Purpose |
| :--- | :--- | :--- |
| `ENVIRONMENT` | `production` | Enables strict secret checks, strips loopback CORS, disables dev Swagger CSP, and enables HTTPS `Secure` cookies & HSTS |
| `SECRET_KEY` | Unique `>=32`-char secret (not dev fallback) | HS256 JWT signing exclusively |
| `CREDENTIAL_SIGNING_KEY` | Independent `>=32`-char secret (`!= SECRET_KEY`) | Active `CREDENTIAL_SIGNING_KEY_ID` (`k2026_cred_v2`) HMAC-SHA256 signing for portfolio credentials |
| `CREDENTIAL_SIGNING_KEY_ID` | e.g. `k2026_cred_v2` | Identifies active key in `ProjectCredential.key_id` |
| `CREDENTIAL_SIGNING_LEGACY_KEY` | Unset (`""`) unless migrating real signed legacy HMACs | Legacy `k1`/`k2026_primary` verification remains disabled by default |
| `CHALLENGE_SIGNING_KEY` | Independent `>=32`-char secret (`!= SECRET_KEY`) | Dedicated HMAC key for spaced-review recall challenges |
| `ALLOWED_ORIGINS` | Comma-separated HTTPS origins (e.g. `https://app.example.com`) | Backend CORS allowlist (`*` and loopback origins stripped automatically) |
| `ALLOWED_APP_ORIGINS` | Comma-separated origin URLs for frontend middleware | Next.js trusted redirect origin validation against `Host` / `X-Forwarded-Host` spoofing |
| `NEXT_PUBLIC_API_URL` | Public HTTPS backend URL | Frontend & middleware API connectivity + `connect-src` CSP |
| `TRUST_PROXY_HEADERS` | `True` only behind trusted ingress | Controls forwarded IP extraction (`TRUSTED_PROXY_IPS`) |
| `TRUSTED_PROXY_IPS` | Exact ingress proxy IPs/CIDRs | Restricts proxy header trust strictly to verified ingress hops |
| `AUTH_THROTTLE_DB_PATH` | Persistent non-temporary path (outside `/tmp` & protected app DB names) | Persistent SQLite WAL login throttle state |
| `ALLOW_UNSAFE_HOST_EXECUTION` | `False` (forced `False` in production) | Blocks host code execution |
| `AI_MOCK_MODE` | `false` or configured as intended (`true` for zero-cost offline pilot) | AI provider execution toggle |

Out-of-band generation example (run locally on operator host; never commit output):
```bash
python -c "import secrets; print('SECRET_KEY=' + secrets.token_urlsafe(48)); print('CREDENTIAL_SIGNING_KEY=' + secrets.token_urlsafe(48)); print('CHALLENGE_SIGNING_KEY=' + secrets.token_urlsafe(48))"
```

---

## 2. TLS Termination & Reverse Proxy Requirements (`SEC-009` / `SEC-013`)

- Terminate TLS 1.2+ at Nginx/Caddy/ALB and forward `X-Forwarded-Proto: https`, `Host`, and `X-Forwarded-Host`.
- Confirm Next.js session cookies (`opportunity_ai_session`) emit `HttpOnly; SameSite=Lax; Secure; Path=/` on both creation (`POST /api/auth/session`) and deletion (`DELETE /api/auth/session`, middleware redirect clear).
- Confirm `Strict-Transport-Security: max-age=31536000; includeSubDomains` and strict `Content-Security-Policy` headers on live HTTPS responses.

---

## 3. Pre-Go-Live Administrative & Database Checklist (`SEC-009` / `SEC-015` / `SEC-008`)

1. **Cold Backup & Alembic Status:** Confirm `alembic current` is `025_auth_token_revocation` (`PRAGMA integrity_check = ok`). Keep cold backup before cutover.
2. **Account Hygiene (`SEC-015`):**
   - Resolve `head_admin` `UID=11` (`admin@opportunity.ai`) per operator approval.
   - Rotate canonical `head_admin` `UID=5` (`admin@opportunityai.com`) password via `/auth/change-password`.
   - Confirm `22` deactivated test admin accounts stay `is_active = 0`.
3. **Containerized Runner Verification (`SEC-008`):**
   - On the target Docker host, pull `python:3.11-slim`, `node:20-alpine`, and `eclipse-temurin:21-jdk-alpine`.
   - Execute `D:/Opportunity/backend/venv/Scripts/python.exe backend/scripts/verify_sec008_docker_smoke.py` and require `all_passed: true`.
   - Authoritative test suites must be supplied before enabling automated milestone passing for the `24` catalog templates.
