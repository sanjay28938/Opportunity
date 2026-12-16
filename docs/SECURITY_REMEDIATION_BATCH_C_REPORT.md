# Security Remediation — Batch C Report (2026-12-13)

Scope: decision-gated items. **No live DB repair, git init, secret rotation, service restart, or deployment performed.** Safe code completions landed with tests; owner/product/legal decisions are documented in `SECURITY_REMEDIATION_BATCH_C_DECISIONS.md` and remain gated. Browser verification for the Pilot settings page is type-check + source-guard test only — live-browser behaviour is NOT VERIFIED until the deployment gate.

## Main — fixed & verified (code)

| ID | Status | Evidence |
|---|---|---|
| M-SEC-10 | Fixed | Deny-by-default route table in `routeSecurity.ts`: explicit role lists for `/plan,/profile,/diagnostic,/recruitment,/projects` (student+head_admin), `/onboarding` (student), `/ideas,/community` (student+college_admin+head_admin), `/settings,/change-password` (all authenticated); unknown protected paths return `[]` (deny → role home). sec013 assertions: hr/hr_pending denied student surfaces, settings still allowed. Backend RBAC unchanged/authoritative. |
| M-SEC-11 | **Partial** (bare wildcards removed; nonce deferred) | Production `connect-src` and `img-src` no longer contain bare `https:` in both CSP sources (`routeSecurity.ts`, `next.config.mjs`); sec013 asserts absence. `unsafe-inline` remains — nonce design is Decisions §4. |
| M-SEC-16 | Code fixed; legal text pending counsel | HR consent now required at schema layer (`HRRegisterRequest.consent_given` must be `True`), persisted on the user (`consent_given` + `consent_timestamp`); signup HR form has a required consent checkbox and sends it; missing/false consent → 422. Privacy page no longer claims backups are erased on deletion (primary-DB deletion + backup expiry/rotation; draft/legal-review notice retained). Live retention periods still need counsel (Decisions §6). |
| M-SEC-20 | Fixed | Deprecated `/api` alias mounts for `admin_pilot` + `recruitment` removed from `main.py` after zero-caller frontend grep; canonical mounts verified working with identical RBAC; aliases now 404 (updated `test_security_batch11_sec015_stage1` + new Batch C inventory test). Rollback = re-add the two `include_router(..., prefix="/api")` lines (noted in code). |

## Pilot — fixed & verified (code)

| ID | Status | Evidence |
|---|---|---|
| P-SEC-08 (residual) | Fixed | Audit events added for `pilot_task_submitted`, `pilot_quick_check_answered`, `subscription_assigned`, `college_package_created`, `college_seat_claimed` (actor/target/college/details; failures swallowed + rolled back so flows never break). Tests assert one row per action with correct target/details. Remaining unaudited surface: none of the Dec-13 named handlers (login/logout already covered; logout bumps token_version). |
| P-SEC-17 | **UI implemented; retention wording corrected; legal sign-off gated** | `/settings` is no longer a stub: account summary + Danger Zone requiring password re-authentication (`authApi.login` verify) + typed `DELETE` confirmation → existing `DELETE /auth/me` → `clearSession()` → `/login`. Privacy page absolute backup claim replaced. Backend cascade test pre-existed (`test_delete_account_cascades_and_preserves_other_users`, green). Live E2E NOT VERIFIED pending deployment gate. |
| PSEC-030 (FK-657) | **Code prevention fixed; live repair PROPOSED (gated)** | Clone investigation complete (Decisions §1): 656 orphan questions / 440 missing concepts + 1 orphan diagnostic row; FK-ON verified on clone (orphan inserts rejected, cascades work). `PRAGMA foreign_keys=ON` engine listener added to both apps' `database.py` with regression tests. Live rows untouched — repair options A/B/C need owner/curriculum decision. |
| P-SEC-23 (prep only) | Git-init gate prepared | `.gitignore` hardened (`scratch/`, `backend/backups/`, `.runtime/`, `.next-*`, `*.log`, DB sidecars, `.env.*`); inspection + exact init sequence in Decisions §5. **No repo created, nothing deleted.** |

## Decisions produced (no silent execution)

`SECURITY_REMEDIATION_BATCH_C_DECISIONS.md`: (§1) FK repair proposal with clone evidence + severity settlement (Medium integrity debt, contingent on clone reachability confirmation); (§2) M-SEC-03 completion-semantics options A/B/C + backfill stance; (§3) session architecture ADR (15-min access + rotating refresh + jti denylist + Pilot BFF/middleware); (§4) CSP nonce residual; (§5) Pilot git-init sequence + clone purge/encrypt options; (§6) legal-text remainder; (§7) residual-risk sign-off table (8 items).

## Tests

- Main: Batch C new (3) + Batch B (incl. updated HR-consent construction) + Batch A + sec015 stage1/2a/2b + recruitment workflow (consent payload updated) + roles/colleges + auth: **57 passed** in the combined run after the one expected consent-payload fix (initial run: 57 passed, 1 failed — `test_recruitment_workflow_complete` hr-signup payload predated required consent; updated and re-passed). Frontend sec010+sec013: **14 passed** (incl. new deny-by-default + CSP assertions). `tsc --noEmit` exit 0.
- Pilot: Batch A+B+C + auth + pilot isolation/journey + recruitment workflow: **53 passed**. Frontend node tests: **12 passed**. `tsc --noEmit` exit 0.
- Live DB hashes unchanged throughout: Main `762dbbf7…2747`, Pilot `7096f276…`.

## Files changed (Batch C)

- Main backend: `app/main.py` (mounts), `app/database.py` (FK-ON, also Pilot), `app/schemas/recruitment.py` + `app/services/recruitment_service.py` (HR consent), tests `test_security_remediation_batchC.py` (new), `test_security_remediation_batchB.py`, `test_recruitment_workflow.py`, `test_security_batch11_sec015_stage1.py`.
- Main frontend: `src/lib/routeSecurity.ts` (route table + CSP), `next.config.mjs` (CSP), `src/app/(auth)/signup/page.tsx` (HR consent), `src/app/privacy/page.tsx` (retention wording), `tests/sec013.test.mjs`.
- Pilot backend: `app/api/pilot.py`, `app/api/subscriptions.py` (audit), `app/database.py` (FK-ON, Batch B test), `tests/test_security_remediation_batchC.py` (new).
- Pilot frontend: `src/app/settings/page.tsx` (deletion UI), `src/app/privacy/page.tsx` (retention wording); root `.gitignore` hardened.
- Docs: this report + `SECURITY_REMEDIATION_BATCH_C_DECISIONS.md`.

## Still open / gated

Decisions §7 residuals (session ADR, CSP nonce, FK repair window, Pilot test-hygiene 131 pre-existing failures, Python CVE NOT TESTED → Batch D, Batch A live gates, Main pending-HR live pool, clone/backups at rest) plus Batch D assurance floor. Rollback = pre-remediation snapshots (Batch A) + per-file restore; no live data was written by Batch C code.
