# OpportunityAI Main — Security Remediation Findings Register (2026-12-13)

Reconciles `MAIN_SECURITY_FINDINGS_REGISTER.md` (M-SEC-01…20), D1/D3/D4/D5/D6/D8/D9/D10/D12/D14/D15, and carried parity/SAST items (`PSEC-010`, `PSEC-020`, `Bandit B103`).

| ID | Orig Sev | Code Status | Live Status | Evidence / Files Changed | Regression Tests |
|---|---|---|---|---|---|
| M-SEC-01 (D1) | **High** (Crit if exposed) | **Fixed–Verified** | **GATED** (pending rotation window) | `backend/app/config.py`, `backend/scripts/rotate_main_signing_keys.py` | `test_security_remediation_batchA.py`, `test_security_remediation_batchE.py` |
| M-SEC-02 | Medium | **Fixed–Verified** | Pending restart | `backend/app/services/subscription_service.py`, `app/schemas/subscription.py` | `test_security_remediation_batchA.py`, `test_subscriptions_and_entitlements_phase7.py` |
| M-SEC-03 (D4) | Medium | **Fixed–Verified** | Pending restart | `backend/app/services/curriculum_service.py`, `app/api/curriculum.py`, `app/services/adaptive_learning_service.py`, `app/schemas/adaptive.py`, `app/services/activity_service.py` | `test_security_remediation_batchF.py`, `test_adaptive_learning_phase3e.py` |
| M-SEC-04 | Low | **Fixed–Verified** | Pending restart + `ENVIRONMENT` | `backend/app/main.py` | `test_security_remediation_batchA.py` |
| M-SEC-05 | Low | **Fixed–Verified** | Pending restart | `backend/app/api/auth.py`, `recruitment_service.py`, `college_service.py` | `test_security_remediation_batchB.py` |
| M-SEC-06 (D10) | Low (Med impact) | **Fixed–Verified** | **GATED** (6 live `hr_pending` test rows) | `backend/app/services/recruitment_service.py` (`is_active=False` on signup) | `test_security_remediation_batchB.py` |
| M-SEC-07 | Low | **Fixed–Verified** | Pending restart | `backend/app/api/agents.py`, `app/agents/tools/registry.py` | `test_security_remediation_batchB.py` |
| M-SEC-08 (D5) | Medium | **Fixed–Verified** | **GATED** (Alembic `027` + restart) | `auth_security.py`, `auth_service.py`, `api/auth.py`, `027_batch_f_refresh_and_reset_tokens.py`, `frontend/src/app/api/auth/session/route.ts`, `lib/auth.ts`, `lib/api.ts`, `login/page.tsx`, `signup/page.tsx`, `change-password/page.tsx` | `test_security_remediation_batchF.py`, `frontend/tests/sec013.test.mjs` |
| M-SEC-09 | Medium | **Fixed–Verified** | Pending frontend deploy | `frontend/src/app/api/auth/session/route.ts`, `frontend/src/lib/routeSecurity.ts` | `frontend/tests/sec013.test.mjs` |
| M-SEC-10 | Low | **Fixed–Verified** | Pending frontend deploy | `frontend/src/lib/routeSecurity.ts` (deny-by-default table) | `frontend/tests/sec013.test.mjs` |
| M-SEC-11 (D6) | Low | **Fixed–Verified** (script nonces; `style-src 'unsafe-inline'` retained for React inline styles) | Pending frontend deploy (verified on `:3017` prod build) | `frontend/src/middleware.ts`, `frontend/src/lib/routeSecurity.ts`, `frontend/src/app/layout.tsx`, `frontend/next.config.mjs` | `frontend/tests/sec013.test.mjs`, `:3017` prod build header+DOM probe |
| M-SEC-12 | Low | **Fixed–Verified** | Pending frontend deploy | `frontend/src/app/agents/page.tsx` | `frontend/tests/sec010.test.mjs` |
| M-SEC-13 | Low | **Fixed–Verified** | Pending frontend deploy | `frontend/src/lib/api.ts` | Code-verified |
| M-SEC-14 | Low | **Fixed–Verified** | Pending restart + deploy | `frontend/src/app/admin/syllabus/page.tsx`, `backend/app/api/admin_syllabus.py` | `test_security_remediation_batchC.py` |
| M-SEC-15 | Low | **Fixed–Verified** | Pending restart + deploy | `backend/app/api/admin_syllabus.py`, `review_publish_service.py`, `frontend/src/**` | `test_security_remediation_batchB.py` |
| M-SEC-16 (D9) | Informational | **Code Fixed** | **GATED** (counsel retention wording) | `HRRegisterRequest.consent_given`, `frontend/src/app/privacy/page.tsx`, `signup/page.tsx` | `test_security_remediation_batchC.py` |
| M-SEC-17 | Low | **Fixed–Verified** | Pending restart | `backend/app/config.py` | `test_security_remediation_batchA.py` |
| M-SEC-18 | Low | **Fixed–Verified** | Runtime `:3000` dev server bound `::` until restart | `frontend/package.json` (`-H 127.0.0.1`) | Script-verified |
| M-SEC-19 (D5) | Medium | **Fixed–Verified** | **GATED** (`.env` `ACCESS_TOKEN_EXPIRE_MINUTES=15` + restart) | `backend/app/config.py` (default `15`), `RefreshToken`, `RevokedToken` | `test_security_remediation_batchF.py` |
| M-SEC-20 | Informational | **Fixed–Verified** | Pending restart | `backend/app/main.py` (deprecated `/api` mounts removed) | `test_security_remediation_batchC.py`, `test_security_batch1a.py` |
| D3-MAIN-FK | Medium (integrity) | **Clone-Verified** | **GATED** (6 `task_hints` rows `1679..1684`) | `backend/app/database.py` (`PRAGMA foreign_keys=ON`); clone repair `6 -> 0` | `test_security_remediation_batchC.py`, clone dry-run |
| D12 | Medium | **Fixed–Verified** | **GATED** (Alembic `027` + email provider choice) | `PasswordResetToken`, `auth_service.py`, `api/auth.py`, `frontend/src/lib/api.ts` | `test_security_remediation_batchF.py` |
| PSEC-010 parity | Medium | **Fixed–Verified** | Pending restart | `backend/app/services/auto_grader_service.py` (no empty-stdout pass) | `test_security_remediation_batchI.py` |
| PSEC-020 parity | Medium | **Fixed–Verified** | Pending restart | `backend/app/services/domain_builder_service.py` (`_is_formula_leading`) | `test_security_remediation_batchI.py` |
| Bandit B103 | Low | **Fixed–Verified** | Pending restart | `backend/app/services/code_runner_service.py` (`0o700`/`0o600`, host uid/gid) | `test_security_remediation_batchI.py`, Bandit `1.9.4` |
| D14 Scanning | Assurance | **Verified Clean** | N/A (tooling) | `requirements.lock.txt`, `.github/workflows/security.yml` | `pip-audit 2.10.1` (`0` CVEs), `bandit 1.9.4` (`0` High), `npm audit` (`0`), secret scan (`0`) |
| D8 Backups | High (data-at-rest) | **Inventoried** | **GATED** (purge/encrypt approval) | `backend/backups/` (~3.5+ GB historical DBs) | Disk & hash inventory |
