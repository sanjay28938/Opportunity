# Security Remediation — Batch A Report (2026-12-13)

Scope: urgent Critical/High code fixes only. **No live secret rotation, no live DB migration, no service restart/deployment performed in this batch.** Those remain gated for separate owner approval (see §Gates).

## Findings addressed

| ID | Sev | Status | Evidence |
|---|---|---|---|
| P-SEC-13 | Critical | **Fixed–Verified in isolated clone; deployment gated** | Clone at `%TEMP%/opencode/pilot-next16` (source copy only): `next 16.5.1`, `npm audit` = 0/0/0/0 (info/low/mod/high/critical total 0), `npm run build` exit 0 (all routes incl. `/login,/pilot/day/1,/admin/pilot,/signup`), smoke `next start -p 3016 -H 127.0.0.1`: all 4 routes HTTP 200. Live Pilot frontend on :3001 **not** upgraded. |
| M-SEC-01 | High | **Code fixed–Verified; live rotation gated** | `backend/app/config.py`: hardcoded `SECRET_KEY`/`CREDENTIAL_SIGNING_KEY` defaults removed (now `""`), non-test environments (development included) fail fast on missing/weak/default/shared secrets via `_validate_production_secret`; `TEST_ENVIRONMENTS={"test","testing"}` exempt. Isolated check: prod-config app import → `docs_url/openapi_url/redoc_url = None`; dev with empty secrets → `ValidationError`. Live `.env` values **not changed** — rotation plan in §Gates. |
| M-SEC-17 | Low | Fixed–Verified | Non-prod `cors_origins` no longer appends `:3001/:3002`; returns exactly the configured list. Regression test asserts env list `== ["http://localhost:3000"]`. |
| M-SEC-04 | Low | Fixed–Verified | `backend/app/main.py`: `docs_url/redoc_url/openapi_url=None` when `is_production_environment(...)`, verified by isolated prod-shaped import. |
| M-SEC-02 | Medium | Fixed–Verified | `claim_college_seat`: rejects cross-college claimant (`user.college_id != pkg.college_id`), idempotent re-claim returns existing status without burning a seat, atomic conditional `UPDATE … WHERE used < max`; `package_code` length-bounded (8–64) in create + claim schemas. New regression test + existing Phase-7 suite pass. |
| P-SEC-01 | High | Fixed–Verified (service-level) | `recruitment_service.ensure_recruitment_request_access` (owner = `req.hr_user_id` or company `created_by_user_id`, or head_admin) wired into get/candidates/shortlist-read/assessments/interviews + `submit_shortlist_to_admin`, `create_assessment`, `schedule_interview`, interview update. Two-HR test: non-owner → 403, owner/head → OK. |
| P-SEC-02 | High | Fixed–Verified | `search_candidates` now filters `consent_given == True`; `invite_candidate` enforces company ownership for non-head_admin HRs (route passes `current_user`). Tests: non-consenting student absent; other-HR invite rejected. |
| P-SEC-09 | Medium (dormant) | Fixed–Verified | `project_runner_service.py` fabricated-pass block (container prints readiness → `passed=True, functional_score=1.0, hidden_tests_passed=5`) replaced with fail-closed `SKIPPED / PROJECT_TEST_HARNESS_NOT_CONFIGURED`, `passed=False`, score 0. Test monkeypatches Docker-available → still never passes. Grading flag remains `PILOT_PROJECT_GRADING_ENABLED=False` (unchanged). |

## Files changed (Batch A)

- Main: `backend/app/config.py`, `backend/app/main.py`, `backend/app/services/subscription_service.py`, `backend/app/schemas/subscription.py`, `backend/tests/conftest.py` (test-only env secrets), `backend/tests/test_security_batch4_sec009.py` (clear injected test env in one prod-rejection test), `backend/tests/test_security_remediation_batchA.py` (new).
- Pilot: `backend/app/services/project_runner_service.py`, `backend/app/services/recruitment_service.py`, `backend/app/api/recruitment.py`, `backend/app/services/talent_discovery_service.py`, `backend/app/api/talent.py`, `backend/tests/test_talent_discovery_phase6.py` (fixture consent/ownership), `backend/tests/test_security_remediation_batchA.py` (new).
- Docs: this report + execution plan (pre-batch).

## Tests

- Main: `test_security_remediation_batchA.py` + sec009/sec013/sec014a + Phase-7 subscriptions + mock/auth suites: **59 passed, 1 failed**. The single failure is the pre-existing environmental `test_live_throttle_db_not_created_by_tests` (live backend legitimately created `.runtime/auth_throttle.db`; not a product defect, unchanged from audit).
- Pilot: `test_security_remediation_batchA.py` + `test_talent_discovery_phase6.py`: **8 passed**. `test_recruitment_workflow.py` + `test_student_recruitment_prep.py`: **2 passed** (see incident below — workflow test harness has since been fixed and re-passed).

## ⚠️ Incident: Pilot test polluted live DB — detected, reversed, harness fixed

Running the existing `test_recruitment_workflow.py` wrote synthetic rows into live `pilot_live.db`: that file overrode the `db_session` fixture with live `SessionLocal()` and used a module-level `TestClient(app)` with no DB override.

Detection: post-run hash check `09a76cdc…` → `9c0e331a…`; read-only diff vs the pre-remediation backup showed **only additions** (4 users, 2 colleges, 1 company, 16 notifications, etc.; all timestamp-tagged synthetic e.g. `student_a_1797142805@iitb.ac.in`, created 2026-12-13 06:20 UTC) and **zero modified pre-existing rows**.

Remediation (same session): deleted exactly those 39 added rows by primary key (child tables first) in one transaction. Post-cleanup: all 81 table counts identical to backup, `integrity_check = ok`. File hash `7096f276…` differs from baseline only due to SQLite page reuse after delete — content verified equal by counts + row-hash comparison. `test_recruitment_workflow.py` was then fixed to use the conftest in-memory fixtures, re-run green, and live hash was unchanged on re-run.

Newly discovered hazard (tracked for Batch B/D): other suites use local tmp-engine `SessionLocal` shadows (safe); `test_data_analyst_authentic_curriculum.py` reads live DB via live `SessionLocal` (read-only selects; depends on live content — do not run during remediation verification).

## Backups / rollback

Pre-batch verified backups in `backend/backups/security-remediation-2026-12-13/` (both apps): DB backup (`integrity ok`), `backend/app` + `frontend/src` source snapshots, `.env` pre-copies (values never printed). Rollback = restore snapshot files / DB backup file. Main additionally has git (mixed with pre-existing dirty tree — restore by file, not by wholesale checkout). No live DB was migrated in this batch.

## Gates (owner approval required before proceeding)

1. **Main signing-key rotation (M-SEC-01 live half):** generate new strong `SECRET_KEY` + `CREDENTIAL_SIGNING_KEY`, write to Main `backend/.env`, restart backend. Effect: **all existing Main sessions/tokens invalidated** (users must log in again); live `.env` currently boolean-verified equal to the old shipped defaults, so rotation is required for the finding to fully close. Recommended window: low-traffic period; bundle with Pilot Next deployment + Main frontend restart so users re-login once.
2. **Pilot Next 16 deployment (P-SEC-13 live half):** replace live `frontend/package.json`/`package-lock.json`/`node_modules` with the verified clone set, rebuild, restart :3001. Clone evidence above; live frontend untouched in Batch A.
3. **Main live `.env` check after code fix:** with defaults removed, a Main backend restart will now fail fast if `.env` keys are missing/weak — rotation (gate 1) must precede/ accompany any Main backend restart.

## Still open after Batch A

All Medium/Low/Informational findings (Batch B/C scope), Batch C decisions (Pilot git init, M-SEC-03 semantics, P-SEC-17 deletion flow, FK-657 clone investigation, legal text), Batch D assurance floor (lockfiles/CI). Python CVE status remains NOT TESTED (no scanners installed; none installed in this batch).
