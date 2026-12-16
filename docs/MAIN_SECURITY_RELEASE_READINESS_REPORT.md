# OpportunityAI Main — Security Release Readiness Report (2026-12-13)

## Overall Verdict: **NOT READY FOR PRODUCTION LIVE TRAFFIC** (Code Ready; Live Cutover & Owner Gates Pending)

All verifiable **code-level** security findings in `D:\Opportunity` (Main) have been remediated, covered by automated regression tests (347 backend security/core tests passed, 16 frontend security tests passed, `tsc` and Next.js 16 production build green, live `:3017` CSP nonce verified), and scanned cleanly (`pip-audit 2.10.1`: 0 CVEs; `bandit 1.9.4`: 0 High; `npm audit`: 0 vulns).

However, **production readiness cannot be declared** until the gated live operations below are explicitly approved and executed, and Pilot (`D:\Opportunity-Pilot`) is remediated in its own workspace session.

---

## 1. Mandatory Pre-Release Gates (Main `D:\Opportunity`)

| Gate | Requirement | Impact | Rollback |
|---|---|---|---|
| **G1 (D1 + D5)** | Execute `python scripts/rotate_main_signing_keys.py --apply`, set `ENVIRONMENT=production` (or `staging`) and `ACCESS_TOKEN_EXPIRE_MINUTES=15` in `backend/.env`, and restart Main backend (`:8000`) & rebuilt frontend (`:3000`). | Forces one-time re-login for all active users; activates all Batch A–I controls in live processes. | Restore `.env.pre-rotation-*` and `source_pre` snapshots; restart services. |
| **G2 (D3 + Alembic 027)** | Take fresh pre-window `opportunity.db` backup, apply approved `DELETE FROM task_hints WHERE task_id NOT IN (SELECT id FROM day_tasks)` (6 rows `1679..1684`), and run `alembic upgrade head` (`026 -> 027`). | Creates `refresh_tokens` and `password_reset_tokens` tables; clears 6 unreachable FK violations. | Stop backend, restore pre-window DB backup (or `alembic downgrade 026_agent_system`). |
| **G3 (D10)** | Owner disposition for the 6 legacy `2026-11-18` `hr_pending` test accounts (`id` `43, 44, 45, 47, 49, 50`, all `is_active=1`, `companies_by_hr=[]`). Recommend setting `is_active=0` or removing synthetic leftovers after verification. | Prevents pre-approval test HR accounts from authenticating. | Restore `is_active=1` or DB backup. |
| **G4 (D8)** | Classify/encrypt/purge the ~3.5+ GB historical DB backups in `backend/backups/` (`opportunity_backup_phase2a_*.db`, etc.) while retaining verified pre-remediation rollback snapshots until post-cutover soak. | Reduces plaintext PII/bcrypt exposure at rest. | Retain encrypted archive before purging originals. |
| **G5 (D9 / D12)** | Counsel sign-off on retention periods in `frontend/src/app/privacy/page.tsx`; configure an email provider (or confirm admin-mediated reset policy with `PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV=false`) before public launch. | Aligns legal disclosures and self-service password reset delivery. | N/A |
| **G6 (Infra)** | Configure TLS reverse proxy (`https://`), `NEXT_PUBLIC_API_URL=https://...`, `ALLOWED_APP_ORIGINS`, `ALLOWED_ORIGINS`, and `AUTH_THROTTLE_DB_PATH` outside code tree on production host. | Ensures HSTS, `Secure` cookies, and production CORS/HTTPS invariants hold in live deployment. | Revert proxy/env config. |

---

## 2. Pilot Scope Disclosure (`D:\Opportunity-Pilot`)

Per workspace isolation guardrails (`AGENTS.md` Rule 4: never touch `D:\Opportunity-Pilot` while working in `D:\Opportunity`), **OpportunityAI Pilot (`D:\Opportunity-Pilot`, `pilot_live.db`, ports `8001`/`3001`) was not modified or tested in this session**. Therefore:
- Pilot D2 (`next 16.5.1` live deployment), D3 (657 Pilot FK orphans + Alembic state), D7 (Pilot `git init`), D11/D12/D13/D14/D15, and consolidated Pilot verification reports remain **NOT EXECUTED / NOT VERIFIED** in this session and require a separate session opened directly on `D:\Opportunity-Pilot`.

---

## 3. Post-Cutover Verification Checklist (After G1–G3 Approval)

1. Confirm live `GET /docs` and `GET /openapi.json` return `404` under production config.
2. Confirm forged JWT signed with old default secret returns `401`.
3. Confirm synthetic student login -> silent refresh (`PUT /api/auth/session`) -> replay check -> logout family revocation (`DELETE /api/auth/session`).
4. Confirm live `PRAGMA foreign_key_check` returns `0` violations and `alembic current` shows `027_batch_f_refresh_and_reset_tokens (head)`.
5. Confirm production headers on `:3000` emit per-request CSP nonces without `unsafe-inline` in `script-src` and without `X-Powered-By`.
