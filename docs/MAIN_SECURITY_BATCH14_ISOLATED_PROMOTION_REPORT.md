# OpportunityAI Main — Batch 14: Isolated Dependency Promotion Candidate & Full Regression Report

**Scope & Isolation:** Executed exclusively inside an isolated promotion candidate (`C:\Users\sanju\.gemini\antigravity\brain\dba80155-88b1-4ac2-8989-a6bba5ae8cc8\scratch\batch14_candidate`) using disposable SQLite clones and ephemeral servers (`127.0.0.1:18014` and `13014`, stopped after verification). **Live source files, manifests, `.venv`, `node_modules`, `D:\Opportunity\backend\opportunity.db`, `D:\Opportunity-Pilot`, Git state, and live services (`8000`, `3000`, `8001`, `3001`) remain completely untouched.**  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (`265` pre-existing dirty/untracked entries preserved prior to writing this report)  
**Date:** 2026-12-09

---

## 1. Exact Candidate Dependency Manifests & Changes

No files in `D:\Opportunity\frontend` or `D:\Opportunity\backend` were modified. Only the isolated candidate directory (`scratch\batch14_candidate\`) contains the following promotion-ready changes:

### 1.1 Frontend Candidate (`batch14_candidate\frontend`)
- **`package.json` & `package-lock.json`:** Updated `"next": "16.5.1"` (reproducibly installed via `npm ci` — `113` packages added, `0` vulnerabilities). `next@16.5.1` bundles patched nested `postcss@8.5.23` cleanly alongside `react@18.3.1` and `react-dom@18.3.1`.
- **`src\app\hr\candidates\[id]\page.tsx` & `src\app\hr\requests\[id]\page.tsx`:** Removed legacy optional `params?: { id: string }` prop wrapper on these two `"use client"` pages (`CandidatePortfolioReviewPage`, `CandidatePortfolioReviewContent`, `RecruitmentRequestDetailPage`); both read route parameters via `useParams()`, preserving compatibility with Next.js 16 async `PageProps`.
- **`tsconfig.json` & `next-env.d.ts`:** Auto-updated cleanly by Next.js 16 `next build` (`"jsx": "react-jsx"`, `.next/dev/types/**/*.ts` include).
- **Next.js 16 Middleware Deprecation Review (`src\middleware.ts` & `next.config.mjs`):**
  - `next build` and `next start` emit two non-blocking middleware deprecation notices (`skipMiddlewareUrlNormalize` → `skipProxyUrlNormalize`, and `middleware` convention → `proxy`) plus a React 18 EOL notice (`upgrade to React 19 before Next 17`).
  - Functional runtime HTTP and browser verification confirmed `src\middleware.ts` executes identically under `next@16.5.1` (`ƒ Proxy (Middleware)`). A broad rename to `proxy.ts` is **not required** for SEC-016 promotion and was intentionally deferred.

### 1.2 Backend Candidate (`batch14_candidate\backend`)
- **`requirements.txt` (minimal direct runtime + OSV transitive floors):**
  ```txt
  fastapi>=0.162.0,<1.0.0
  uvicorn[standard]>=0.54.0,<1.0.0
  pydantic>=2.14.1,<3.0.0
  pydantic-settings>=2.16.1,<3.0.0
  email-validator>=2.3.0,<3.0.0
  sqlalchemy>=2.1.6,<3.0.0
  alembic>=1.20.1,<2.0.0
  bcrypt>=4.3.0,<5.0.0
  pyjwt>=2.15.1,<3.0.0
  rfc8785==0.1.4
  google-genai>=2.33.0,<3.0.0
  # Minimum security floors for transitive dependencies (OSV-patched)
  dnspython>=2.9.2,<3.0.0
  opentelemetry-api>=1.45.2,<2.0.0
  pyasn1>=0.6.5,<1.0.0
  ```
- **`requirements-dev.txt`:** `-r requirements.txt`, `pytest>=9.0.3,<10.0.0`, `httpx>=0.28.1,<1.0.0`.
- **`requirements.lock`:** Cleanly reproduces `51` app/dev packages (`fastapi==0.166.0`, `SQLAlchemy==2.1.10`, `pydantic==2.14.4`, `rfc8785==0.1.4`, `dnspython==2.9.2`, `opentelemetry-api==1.46.1`, `pyasn1==0.6.5`, `pytest==9.2.0`, `httpx==0.29.0`) + `pip==26.3` (`52` installed packages total; `0` OSV advisories verified in Batch 13).
- **Candidate Isolated Config (`batch14_candidate\backend\.env` & `db_rehearsal/`):** Candidate `DATABASE_URL`, `AUTH_THROTTLE_DB_PATH`, and `ALLOWED_ORIGINS` pointed strictly to `scratch\batch14_candidate\db_rehearsal\browser_candidate.db` / `browser_throttle.db` and `http://localhost:13014,http://127.0.0.1:13014`, with `AI_MOCK_MODE=true` and `ALLOW_UNSAFE_HOST_EXECUTION=False`.

---

## 2. Full Frontend Regression Results (`batch14_candidate\frontend`)

### 2.1 Audit, TypeScript, Unit/Security, Visualizer & Production Build
| Check | Command (inside `batch14_candidate\frontend`) | Result |
|---|---|---|
| **Clean Reproducible Install** | `npm ci` | **PASS** (`113` added, `0` vulnerabilities) |
| **Security Audit** | `npm audit --json` | **PASS** (`{"info":0,"low":0,"moderate":0,"high":0,"critical":0,"total":0}`) |
| **TypeScript Check** | `npx tsc --noEmit` | **PASS** (Exit `0`, `0` errors) |
| **Frontend Security Tests** | `node --test tests/sec010.test.mjs tests/sec013.test.mjs` | **PASS** (`14 passed, 0 failed, 0 skipped`) |
| **Visualizer DOM & Registry Suite** | `npx --yes --offline tsx scripts/test-visualizers-dom.ts` | **PASS** (`32 passed / 32 total`: `15` step-mutating visualizers, `16` boundary regression visualizers, `62` `CLIENT_VISUALIZER_REGISTRY` entries verified) |
| **Production Build** | `npm run build` | **PASS** (`38/38` static/dynamic App Router routes + `ƒ Proxy (Middleware)`) |

### 2.2 Isolated Server HTTP Security, Headers, CORS, Cookies & 10-Domain Matrix (`13014` / `18014`)
- **Loopback Redirect Origin Preservation:** `GET http://127.0.0.1:13014/admin` → `307 Location: http://127.0.0.1:13014/login?next=%2Fadmin`; `GET http://localhost:13014/admin` → `307 Location: /login?next=%2Fadmin` (neither hops between `127.0.0.1` and `localhost`).
- **Host / X-Forwarded-Host Spoofing & Trusted Proxy HSTS:**
  - `Host: evil.example` & `X-Forwarded-Host: evil.example` rejected cleanly (`evil.example` absent from `Location`).
  - With configured `ALLOWED_APP_ORIGINS=https://portal.example.edu` + `X-Forwarded-Proto: https` + `X-Forwarded-Host: portal.example.edu`: `307 Location: https://portal.example.edu/login?next=%2Fadmin` and `Strict-Transport-Security: max-age=31536000; includeSubDomains` emitted. On loopback HTTP, HSTS is intentionally omitted.
- **Security Headers Across Responses:** `Content-Security-Policy` (prod `script-src 'self' 'unsafe-inline'`, `connect-src 'self' http://127.0.0.1:18014 https:`, `frame-ancestors 'none'`), `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Permissions-Policy`, and `Referrer-Policy` confirmed on `/login` (`200`), redirects (`307`), `/verify/nonexistent-cred-404` (`200`), and `/api/auth/session` (`405`).
- **Session Cookie Creation & Deletion Parity (`POST`/`DELETE /api/auth/session`):**
  - HTTP loopback: `HttpOnly; SameSite=lax; Path=/` (create `Max-Age=86400`, delete `Max-Age=0`).
  - HTTPS proxy (`X-Forwarded-Proto: https`): `Secure; HttpOnly; SameSite=lax; Path=/` on **both** create and delete.
- **CORS (`127.0.0.1:18014`):** `OPTIONS`/`GET` allowed for `http://127.0.0.1:13014` and `http://localhost:13014` (`Allow-Credentials: true`); disallowed `https://evil.example` returned `OPTIONS 400` without `Access-Control-Allow-Origin`. *(Note: backend `ALLOWED_ORIGINS` requires comma-separated string syntax, not JSON bracket notation.)*
- **All 10 Domain Routes (`GET /domains/registry/all` & `/curriculum/weeks?domain_id=1..10`):**
  - Domains `1–4` (`ACTIVE`, `enrollable=True`): HTTP `200` (`D1=26`, `D2=2`, `D3=2`, `D4=26` published weeks exposed cleanly).
  - Domain `5` (`Forward Deployed Engineer`, `AUTHORING_ONLY`, `enrollable=False`): `GET /curriculum/weeks?domain_id=5` → HTTP `400`, `POST /profile/change-domain` (`domain_id=5`) → HTTP `400`.
  - Domains `6–10` (`COMING_SOON`, `enrollable=False`): `GET /curriculum/weeks?domain_id=6..10` → HTTP `200 []`, `POST /profile/change-domain` (`domain_id=6`) → HTTP `400`.

### 2.3 Real Browser Verification (`browser` Subagent on `127.0.0.1:13014` & `localhost:13014`)
Host telemetry (`BROWSER_HOST_FACTS`) confirmed visited origins `http://localhost:13014, http://127.0.0.1:13014`, zero blocked origins, `0` console errors, `0` uncaught page errors, `0` failed HTTP `>=400` requests, and `final_step_46.png` captured and visually inspected:
- **Unauthenticated Redirect Preservation:** `/admin` preserved both `http://127.0.0.1:13014/login?next=%2Fadmin` and `http://localhost:13014/login?next=%2Fadmin`.
- **Student Auth, Reload, Role Guards & Logout:** Signed in (`b14_student`), survived reload on `/dashboard`, redirected back to `/dashboard` from `/admin`, `/college/dashboard`, and `/hr/dashboard`; logged out to `/login`, with post-logout `/dashboard` blocked to `/login?next=%2Fdashboard`.
- **10-Domain Switcher UI, Curriculum, ConceptReader, Visualizer, Mobile & Career Pages:**
  - Dashboard domain switcher rendered all 10 domains cleanly (4 active, 1 authoring-only disabled, 5 coming-soon disabled).
  - Navigated `/curriculum` → `/curriculum/day/1/1`, opened Concept #1 in `ConceptReader`, stepped interactive visualizer (`Step 1 of 4` → `Step 2 of 4`), verified mobile `390×844` layout (`375.2px` bounding box width, `0` horizontal overflow), and verified `/projects`, `/portfolio`, and `/recruitment` all loaded with `0` errors.
- **Signup & Forced Password Change:** Registered fresh student on `http://localhost:13014/signup` (`CAMPUS-2026`) → `/onboarding` → logged out; signed in with `must_change_password=True` on `http://127.0.0.1:13014/login` → gated to `/change-password` (trying `/dashboard` redirected back to `/change-password`) → updated password → authenticated session → logged out.
- **Role Portals:** Verified `college_admin` (`/college/dashboard`, blocked from `/admin`), `head_admin` (`/admin` and `/admin/syllabus` with all 10 domains), `hr` (`/hr/dashboard` and `/hr/requests/new`, blocked from `/admin`), and `hr_pending` (`/hr/pending`, redirected back from `/hr/dashboard`).

---

## 3. Full Backend Regression Results (`batch14_candidate\backend`)

- **Full Suite Command:** `scratch\batch14_candidate\backend\.venv\Scripts\python.exe -m pytest tests -v -rs --tb=short` (`76` test files, **`728` tests collected**)
- **Initial Candidate Run:** **`719 passed, 9 failed, 0 skipped, 12 warnings`** in `349.35s` (`SyntaxWarning`s in `data_analyst_knowledge.py` + Starlette `httpx2` warning).
- **Root Cause & Verification of the 9 Initial Failures:**
  1. **`7` Candidate-Layout Copy Artifacts (Verified `33 passed, 0 failed` on targeted re-run once candidate `.gitignore` + `?mode=ro` `opportunity.db` clone were placed temporarily in `batch14_candidate` and removed afterward with SHA-256 unchanged):**
     - `tests/test_security_batch9a_sec014a.py::test_default_throttle_db_path_is_persistent_and_non_public` (`1` failure: looked for `BACKEND_DIR.parent / ".gitignore"` absent from initial minimal candidate copy).
     - `tests/test_phase2a_curriculum.py` (`2` failures) & `tests/test_phase2b_tasks.py` (`4` failures: clone tests that open `backend/opportunity.db?mode=ro` and clone into `tmp_path`).
     - Effective candidate backend score across complete repo layout: **`726 passed, 2 failed, 0 skipped`** (`728` total).
  2. **`2` Known Legacy Pre-SEC-009 Expectations in `tests/test_part_a_portals.py` (Not Regressions):**
     - `test_college_admin_provisioning_and_forced_password_gate` (`L152`): expects old JWT `admin_headers` to still return `200` on `/auth/me` after `POST /auth/change-password`; SEC-009 intentionally bumps `token_version` and returns **`401`**.
     - `test_deactivated_admin_cannot_login_or_call_api` (`L207`): expects `403` for a deactivated user's pre-existing JWT; SEC-009 returns **`401 Unauthorized`** during `get_current_user`.
- **Domain & Security Coverage Verified Passing:** Authentication & token revocation (`SEC-009`), RBAC & tenant isolation (`SEC-001`..`SEC-007`), CUI & mastery evidence (`SEC-002`), project runner fail-closed behavior (`SEC-008`), frontend XSS/URL sanitizer guards (`SEC-010`), AST/JS code-runner restriction validation (`SEC-011`), CSV formula injection (`SEC-012`), CORS/CSP/HSTS headers (`SEC-013`), throttling/IP/password hardening (`SEC-014`/`014A`), seed/keyring/rehearsal checks (`SEC-015`), recruitment & portfolio verification, academic curriculum & semester onboarding, all-domain validation, zero-paid-AI compliance, and Main/Pilot isolation tests.
- **SEC-008 Real Docker Limitation Retained:** Verified on this host that `docker` CLI/daemon is not installed (`docker : The term 'docker' is not recognized`). All `SEC-008` fail-closed `environment_unavailable` / malformed-result / zero-credit tests passed cleanly, while **real Docker container execution (`ALLOWED_UNSAFE_HOST_EXECUTION=False`) remains unexecuted until deployed on a Docker-enabled host**.

---

## 4. Migration Rehearsal on Disposable Clone Only (`022` → Stamp `024` → Upgrade `025` → Rollback)

Executed strictly on `batch14_candidate\db_rehearsal\opportunity_clone.db` cloned from verified cold backup `opportunity_cold_backup.db` (`SHA-256: 248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`):

1. **Pre-Migration Baseline:** `alembic_version = [('022_add_profile_degree_duration_and_semester',)]`, `PRAGMA integrity_check = [['ok']]`, `user_token_states` & `revoked_tokens` absent, row counts: `users=113`, `profiles=52`, `student_projects=18`, `project_credentials=18`, `project_milestone_attempts=0`, `concept_understanding_records=36`, `audit_logs=127`, `spaced_review_items=0`. *(Note: `PRAGMA foreign_key_check` reports 6 pre-existing orphaned `task_hints` rows `1679..1684 -> day_tasks` present identically in live `opportunity.db` before and after migration.)*
2. **Schema Comparison & `23` Missing SQL-Level Server Defaults:** Compared against a freshly created `alembic upgrade 024` DB. All columns/types/nullability/PKs/FKs across the `12` tables of `023`+`024` match, with `23` missing SQL `DEFAULT` constraints (`dflt_value=None` on `NOT NULL` columns) across `6` tables:
   - `spaced_review_items` (`2`): `interval_days` (`'3'`), `repetition_number` (`'1'`)
   - `project_templates` (`5`): `difficulty_level` (`'1'`), `tier` (`'foundational'`), `version` (`'1'`), `test_suite_version` (`'v1.0.0'`), `is_active` (`1`)
   - `student_projects` (`3`): `status` (`'in_progress'`), `current_milestone_index` (`'0'`), `workspace_version` (`'1'`)
   - `project_milestone_attempts` (`11`): `milestone_type` (`'feature_implementation'`), `passed` (`0`), `functional_score` (`'0.0'`), `rubric_score` (`'0.0'`), `hint_level_unlocked` (`'0'`), `hint_disqualified_for_cui` (`0`), `defect_reproduced_pre_patch` (`0`), `defect_repaired_post_patch` (`0`), `is_infrastructure_failure` (`0`), `hidden_tests_passed` (`'0'`), `hidden_tests_total` (`'0'`)
   - `project_cui_evidence_ledger` (`1`): `hint_level` (`'0'`)
   - `project_reviews` (`1`): `review_type` (`'PEER'`)
   - **Implication for Raw SQL Inserts:** SQLAlchemy ORM writes supply application defaults cleanly, so FastAPI runtime workflows and migration `025` (which references only `users.id`) are unaffected; however, **any direct/raw SQL `INSERT` script or external ETL omitting those `23` `NOT NULL` columns will raise `NOT NULL constraint failed` until explicit column values or table rebuilds add DDL defaults**.
3. **Stamp `024` & Upgrade `025` (`alembic`):**
   - `alembic stamp 024_practical_projects_and_student_portfolio` → Exit `0`.
   - `alembic upgrade 025_auth_token_revocation` → Exit `0`.
   - Verified `user_token_states` (`user_id` PK/FK CASCADE, `token_version` default `'1'`, `updated_at`) and `revoked_tokens` (`id`, `jti` unique idx, `user_id` FK CASCADE, `expires_at`, `revoked_at`, 4 indexes), `alembic_version = [['025_auth_token_revocation']]`, `PRAGMA integrity_check = [['ok']]`, and zero loss across all existing tables.
4. **Runtime Token-Version & Logout Verification (on copy of upgraded clone):**
   - Verified `/auth/logout` recorded `RevokedToken` (`revoked_count=1`) and immediately rejected the logged-out JWT (`401`).
   - Verified `/auth/change-password` incremented `UserTokenState.token_version` (`token_version=2`), invalidated pre-change JWT (`401`), and allowed login with the new password (`200`).
5. **Rollback Rehearsal:** Restoring `opportunity_cold_backup.db` → `opportunity_clone.db` restored exact pre-migration SHA-256 (`ROLLBACK_HASH_MATCH: True`), `alembic_version` `022`, and absence of `025` tables.

---

## 5. Academic Readiness Guard (`R-14` Curriculum Findings — Read-Only Recheck)

Passing security and dependency checks **does NOT mean Main is academically ready for full 26-week release**. Read-only inspection of `D:\Opportunity\backend\opportunity.db` and codebase confirms:

1. **Draft Curriculum Leakage (`R-14 Batch A1` Partial Mitigation):**
   - Student APIs/services now enforce `CurriculumDay.status == "published"` and `Concept.status == "published"` (`is_day_published_for_student`, `is_concept_published_for_student` verified in [`curriculum_service.py`](file:///D:/Opportunity/backend/app/services/curriculum_service.py), blocking D2/D3 `W3–26` draft days cleanly to `2` weeks `[1, 2]`).
   - **Remaining DB Gap:** Live `opportunity.db` still contains `168` `draft` days each in D2/D3 and `1,767` `draft` concepts across active D1–D4 (`504` D1, `24` D2, `614` D3, `625` D4), while D1 and D4 `curriculum_weeks` remain `26/26 published` (exposing empty Weeks `3–26` week shells).
2. **Week 2 Quick-Check Deadlock (`R-14 Batch A2` UI Unblocked / DB Unauthored):**
   - `ConceptReader.tsx` now handles `0`-QC concepts without deadlocking Practice Tasks or fabricating CUI (`"No Quick Checks Configured Yet"` → `"Mark Concept Reviewed & Continue"`).
   - **Remaining DB Gap:** `135` active Week `1–2` concepts across D1–D4 still have `0` Quick Checks (`D1=27`, `D2=36`, `D3=33`, `D4=39` — including all `84` Week 2 concepts).
3. **Missing Hints (`R-14 Batch B/E` Unremediated):** `168 / 182` tasks in **Java Developer (`D1`)** still have `0` rows in `task_hints` (HTTP `400` on hint requests).
4. **Python & Full Stack Starter/Reference Mismatches (`R-14 Batch D` Unremediated):** `168` D2 Python Weeks `3–26` tasks still share `def solution(values: list[int])` boilerplate mismatched to reference/expected outputs, and `154` D3 Full Stack Weeks `3–26` tasks still contain `export function solveChallenge` ES-module starters incompatible with CommonJS execution.
5. **Data Analyst Repetitive Content & SQLite/Postgres Incompatibility (`R-14 Batch E` Unremediated):** `110` D4 Weeks `3–26` tasks still repeat identical `"Regional Sales"` Pandas solutions, `22` D4 tasks still use PostgreSQL `::numeric` casts unsupported in SQLite, and `W1D1` still assigns Python (`def calculate_saas_metrics`) prior to Week 2 (`W1D2–D3` `spreadsheet_analysis` tasks were safely converted to non-executable guided mode by `R-14 Batch A3`).
6. **CUI & Spaced-Revision Prerequisites (`R-14 Batch B` Unremediated):** `understanding_service.py:70-72` requires both `transfer_score` and `debug_score`; however, Domains `1` (Java), `3` (Full Stack), and `4` (Data Analyst) still have **`0` `debug` tasks** (`D2 Python` has `2`), `spaced_review_items` has **`0` rows**, and `concept_understanding_records` holds only `36` synthetic `VERIFIED_MASTERED` rows.
7. **Beginner Progression & Semester-Budget Alignment (`R-14 Batch C / F` Unremediated):** Java `W1D6` still places `ArrayList` / `Generics` / `Iterators` ahead of `W2D1` OOP `Classes`; `curriculum_splitter_service.py` does not incorporate `current_semester`, `52 / 52` live `profiles` have `current_semester IS NULL`, `curriculum_service.py` has only `2` `starting_knowledge` references (unused for `/today` & `/weeks` starting offsets), and `project_templates` still holds `18` synthetic rows under `domain_id = 1` only.

---

## 6. Remaining Security & Deployment Blockers Before Live Promotion

1. **Docker Daemon Required for `SEC-008` Live Container Smoke Test:** Real sandbox execution (`ALLOW_UNSAFE_HOST_EXECUTION=False`) cannot be verified locally until executed on a Docker-enabled target host.
2. **Production Secret & Keyring Configuration (`SEC-009` / `SEC-015`):** Production deployment requires distinct, high-entropy `SECRET_KEY`, `CREDENTIAL_SIGNING_KEY`, configured `CREDENTIAL_SIGNING_LEGACY_KEY` / `CREDENTIAL_SIGNING_KEYS` (`k1` verification if retaining existing credentials), and `ALLOWED_APP_ORIGINS` behind TLS.
3. **Database Schema Stamp + `025` Upgrade (`opportunity.db`):** Live DB still sits at `022`; promoting auth token revocation requires an approved cold backup, `alembic stamp 024_practical_projects_and_student_portfolio`, and `alembic upgrade 025_auth_token_revocation` (plus addressing `SEC-015 Stage 2B` test-admin deactivations once approved).
4. **Live Workspace Cleanup & Lockfile Promotion (`SEC-016`):** Live manifests (`next@^14.2.15`, `requirements.txt` missing `rfc8785`), root/backend accidental artifacts (`0])`, `15).all()])`, `2')`, `opportunity.db` 0 B, `'`, `PID`), and the 2 legacy test assertions in `tests/test_part_a_portals.py` await explicit approval before touching the working tree.
5. **Academic Readiness (`R-14` Batches `B–F`):** Curriculum authoring and semester-budget/debug-task wiring remain mandatory before exposing Weeks `3–26` or advertising full 6-month curriculum completion.

---

## 7. Integrity Confirmation (Live Source, DBs, Git & Services Untouched)

- **Main Database (`D:\Opportunity\backend\opportunity.db`):** Size `88,674,304` B, SHA-256 `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`, `PRAGMA integrity_check: [('ok',)]`, `alembic_version: [('022_add_profile_degree_duration_and_semester',)]` *(unchanged)*.
- **Pilot Database (`D:\Opportunity-Pilot\backend\pilot_live.db`):** Size `8,290,304` B, SHA-256 `F4C18DD5268E36E6D901C3444CFEFA84F1C39773B0C1EB94233664A6EF183C9B`, `PRAGMA integrity_check: [('ok',)]`, timestamp `08-12-2026 14:51:59` *(unchanged)*.
- **Git & Live Manifests:** Branch `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (`265` pre-existing dirty/untracked items preserved); live `frontend/package.json` still `"next": "^14.2.15"`, live `backend/requirements.txt` still omits `rfc8785`.
- **Flags & Ports:** `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False`; live ports `8000: True`, `3000: True`, `8001: True`, `3001: True`; candidate ports stopped (`18014: False`, `13014: False`).

**Stopped cleanly after producing this report. Awaiting explicit approval before promoting candidate files, cleaning workspace artifacts, or running live database migrations.**
