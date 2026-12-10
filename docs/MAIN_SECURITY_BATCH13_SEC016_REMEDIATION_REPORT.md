# OpportunityAI Main — SEC-016 Batch 13: Dependency Security & Migration Safety Review Report

**Scope & Isolation:** Executed exclusively in isolated scratch environments (`scratch\batch13_isolated\frontend`, `scratch\batch13_isolated\backend_venv`, and disposable SQLite schemas). **Zero live files in `D:\Opportunity\frontend`, `D:\Opportunity\backend`, live `opportunity.db`, `D:\Opportunity-Pilot`, or running services were modified.**  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  
**Date:** 2026-12-09

---

## 1. Exact Dependency Advisories & Fixed Versions

### 1.1 Frontend Advisories (`D:\Opportunity\frontend` Baseline: `next@14.2.35`, Nested `postcss@8.4.31`)
Live `package-lock.json` locks `"next": "14.2.35"` (`14.2.35` is the final release of the EOL `14.x` branch — no fixed `14.x` release exists) and bundles nested `node_modules/next/node_modules/postcss@8.4.31` (top-level `postcss` is `8.5.31`). Both `next@15.5.29` (`backport`) and `next@16.5.1` (`latest`) declare `peerDependencies.react: "^18.2.0 || ... || ^19.0.0"` (compatible with `react@18.3.1` / `react-dom@18.3.1` and Node `v22.19.0`).

#### A. `next@14.2.35` (`CRITICAL` — `26` Direct Advisories)
| Severity | Advisory ID | Vulnerability / Exploit Condition | Affected Range | Patched Floor |
|---|---|---|---|---|
| **Critical** | `GHSA-p293-qw3h-jr36` | Unauthenticated Remote Code Execution on Windows-hosted servers (CVSS `9.0`, CWE-22) | `>=13.4.0 <15.5.24` | `>=15.5.24` |
| **Critical** | `GHSA-2xp9-vwfh-vxw4` | Unauthenticated RCE in Image Optimization API when AVIF files are used | `>=10.0.0 <15.5.24` | `>=15.5.24` |
| **Critical** | `GHSA-2464-fhr4-w9xw` | Unauthenticated RCE in Image Optimization API when SVG files are used | `>=10.0.0 <=15.5.27` | `>=15.5.28` |
| **High** | `GHSA-h25m-26qc-wcjf` | HTTP request deserialization DoS in React Server Components | `>=13.0.0 <15.0.8` | `>=15.0.8` |
| **High** | `GHSA-q4gf-8mx6-v5v3`, `GHSA-8h8q-6873-q5fj`, `GHSA-m99w-x7hq-7vfj`, `GHSA-p3m5-59mp-jv5r` | Server Components & App Router Server Actions DoS (CWE-770 / CWE-834) | `>=13.0.0 <=15.5.27` | `>=15.5.28` |
| **High** | `GHSA-c4j6-fc7j-m34r`, `GHSA-89xv-2m56-2m9x`, `GHSA-p9j2-gv94-2wf4` | SSRF via WebSocket upgrades (`8.6`), custom server Actions, and rewrites | `>=12.0.0 <15.5.21` | `>=15.5.21` |
| **High** | `GHSA-36qx-fr4f-26g5` | Middleware / Proxy bypass in Pages Router with i18n (`7.5`) | `>=12.2.0 <15.5.16` | `>=15.5.16` |
| **Moderate** | `GHSA-9g9p-9gw9-jx7f`, `GHSA-ggv3-7p47-pfv8`, `GHSA-3x4c-7xq6-9pq8`, `GHSA-ffhc-5mcf-pf4q`, `GHSA-gx5p-jg67-6x7h`, `GHSA-h64f-5h5j-jqjh`, `GHSA-wfc6-r584-vfw7`, `GHSA-68g3-v927-f742`, `GHSA-4633-3j49-mh5q`, `GHSA-4c39-4ccg-62r3`, `GHSA-955p-x3mx-jcvp`, `GHSA-pc58-hwjq-p385` | Rewrites HTTP smuggling, Image Optimizer DoS/disk growth, CSP nonce XSS, `beforeInteractive` XSS, RSC/response cache confusion, internal endpoint disclosure, forwarded response injection | `<15.5.29` (`<=15.5.28`) | `>=15.5.29` |
| **Low** | `GHSA-3g8h-86w9-wvmq`, `GHSA-vfv6-92ff-j949` | Middleware/Proxy redirect cache poisoning & RSC cache-busting collision | `>=12.2.0 <15.5.16` | `>=15.5.16` |

- **Smallest Patched Next.js Release:** **`next@15.5.29`** eliminates all `26` direct `next` advisories (`0` direct `next` vulnerabilities), **but** still bundles direct dependency `"postcss": "8.4.31"` (meaning npm `overrides` did not resolve nested `node_modules/next/node_modules/postcss`, leaving `1 High` + `1 Moderate` rollup in `npm audit`).
- **Smallest Zero-Vulnerability Patched Next.js Release:** **`next@16.5.1`** (`dependencies.postcss: "8.5.23"`), which eliminates **all `26` `next` advisories AND all `4` nested `postcss` advisories** (`0 vulnerabilities` in `npm audit --json`).

#### B. Nested `postcss@8.4.31` (`HIGH` — Inside `node_modules/next/node_modules/postcss`)
| Severity | Advisory ID | Title / Exploit Condition | Affected Range | Fixed Floor |
|---|---|---|---|---|
| **Moderate** | `GHSA-qx2v-qp2m-jg93` | XSS via unescaped `</style>` in CSS stringify output (CVSS `6.1`, CWE-79) | `<8.5.10` | `>=8.5.10` |
| **High** | `GHSA-6g55-p6wh-862q` | Arbitrary `.map`/file read via attacker-controlled `sourceMappingURL` (CVSS `7.5`, CWE-22) | `<=8.5.11` | `>=8.5.12` |
| **Moderate** | `GHSA-fxqj-rqcc-2cmp` | Incomplete fix for `GHSA-6g55-p6wh-862q` when `from` is unset | `<=8.5.22` | `>=8.5.23` |
| **High** | `GHSA-r28c-9q8g-f849` | Path traversal in previous source-map auto-loading (`7.5`, CWE-22) | `<=8.5.17` | `>=8.5.18` |

- **Resolution:** Resolved cleanly by **`next@16.5.1`** (which ships `postcss@8.5.23`). Not resolved automatically by `next@15.5.29` (which pins `postcss@8.4.31`), nor did `"overrides": { "next": { "postcss": "^8.5.31" } }` override Next's bundled direct range when tested in `scratch\batch13_isolated\frontend`.

### 1.2 Backend Advisories & Missing Startup Dependency (`Python 3.13.7`)
| Package (Current `.venv`) | Direct / Transitive & Role | Exact OSV / CVE IDs & Exploit Conditions | Affected Range | Fixed Version & Py `3.13.7` Status | Compatibility Assessment |
|---|---|---|---|---|---|
| **`rfc8785==0.1.4`** *(MISSING from `requirements.txt`)* | **Direct runtime** (`portfolio_verification_service.py:8`, loaded at startup) | `0` OSV advisories; missing declaration causes `ModuleNotFoundError` on clean install | Missing in `requirements.txt` | Pin `rfc8785==0.1.4` (`requires_python` compatible, `0` runtime deps) | Safe & required immediately |
| **`dnspython==2.9.0`** | **Transitive runtime** (via `email-validator>=2.3.0`) | `GHSA-vvf4-9x63-8xvv` / `CVE-2026-128089` (High, CVSS `7.5`): WKS zone-file parser memory/CPU exhaustion | `<2.9.2` | **`2.9.2`** (`>=3.11`, verified cleanly in Py `3.13.7`) | Safe patch bump; preserves `email-validator` |
| **`opentelemetry-api==1.45.1`** | **Transitive runtime** (via `fastapi>=0.162.0`) | `GHSA-mf5v-w3w3-f6cg` / `CVE-2026-126360` (Low, CVSS `5.3`): `TraceContextTextMapPropagator.extract()` ReDoS on crafted `traceparent` | `<1.45.2` | **`1.46.1`** (`>=1.45.2`, `>=3.10`, verified cleanly in Py `3.13.7`) | Safe bump; zero OpenTelemetry breaking changes observed |
| **`pyasn1==0.6.4`** | **Transitive runtime** (via `pyasn1-modules` / `google-auth` / `google-genai`) | `GHSA-2qm8-x737-gmw5` (`CVE-2026-119196`), `GHSA-9m75-vc3g-4x39` (`CVE-2026-119195`), `GHSA-fm9c-5rcf-2q5p` (`CVE-2026-119194`), `GHSA-mm57-4v3p-rchx` (`CVE-2026-119197`) (High, CVSS `7.5`): quadratic CPU DoS decoding constructed ASN.1 / REAL / BIT STRING / schemaless BER/DER inputs | `<0.6.5` | **`0.6.5`** (`>=3.8`, verified cleanly in Py `3.13.7`) | Safe patch bump; preserves `google-auth` & `google-genai` |
| **`pytest==8.4.2`** | **Direct dev/test only** (unused in prod) | `GHSA-6w46-j5rx-g56g` / `PYSEC-2026-1845` / `CVE-2025-71176` (`CVSS 7.3` local UNIX `/tmp/pytest-of-{user}` privilege/DoS race; not applicable on Windows or runtime) | `<9.0.3` | **`9.2.0`** (`>=9.0.3`, `>=3.10`, verified cleanly in Py `3.13.7`) | Safe; recommend splitting into `requirements-dev.txt` (`pytest`, `httpx`) |

*(Note: Bundled `pip 25.2` in new venvs has 12 OSV advisories fixed in `pip 26.3`, verified updated inside isolated `backend_venv`.)*

---

## 2. Files Changed in Isolated Remediation Only

Live `D:\Opportunity` source, manifest, lockfile, and `.venv` files remain **untouched**. All modifications occurred strictly inside `C:\Users\sanju\.gemini\antigravity\brain\dba80155-88b1-4ac2-8989-a6bba5ae8cc8\scratch\batch13_isolated\`:

1. **`scratch\batch13_isolated\frontend\package.json` & `package-lock.json`:**
   - Evaluated both `"next": "15.5.29"` and `"next": "16.5.1"`; locked candidate `"next": "16.5.1"` (updating `package-lock.json` consistently across `155` entries).
2. **`scratch\batch13_isolated\frontend\src\app\hr\candidates\[id]\page.tsx` & `src\app\hr\requests\[id]\page.tsx`:**
   - Removed legacy optional `params?: { id: string }` prop wrapper on these two `"use client"` pages (`CandidatePortfolioReviewPage`, `CandidatePortfolioReviewContent`, `RecruitmentRequestDetailPage`). Both already read `id` via Next.js `useParams()`, making them type-compatible across **Next 14, Next 15, and Next 16** (`Next 15+` changed `PageProps.params` to `Promise<any>`, which otherwise fails `next build`).
3. **`scratch\batch13_isolated\requirements.txt`, `requirements-dev.txt`, and `requirements.lock`:**
   - Minimal direct runtime manifest (`requirements.txt`): `fastapi>=0.162.0,<1.0.0`, `uvicorn[standard]>=0.54.0,<1.0.0`, `pydantic>=2.14.1,<3.0.0`, `pydantic-settings>=2.16.1,<3.0.0`, `email-validator>=2.3.0,<3.0.0`, `sqlalchemy>=2.1.6,<3.0.0`, `alembic>=1.20.1,<2.0.0`, `bcrypt>=4.3.0,<5.0.0`, `pyjwt>=2.15.1,<3.0.0`, **`rfc8785==0.1.4`**, `google-genai>=2.33.0,<3.0.0`, plus minimum patched security floors for transitive runtime dependencies (`dnspython>=2.9.2,<3.0.0`, `opentelemetry-api>=1.45.2,<2.0.0`, `pyasn1>=0.6.5,<1.0.0`).
   - Development manifest (`requirements-dev.txt`): `-r requirements.txt`, `pytest>=9.0.3,<10.0.0`, `httpx>=0.28.1,<1.0.0`.
   - Generated clean lockfile (`requirements.lock`): `51` lean application/dev packages (`0` unused `.venv` extras like `matplotlib`/`pandas`/`numpy`/`pillow`).

---

## 3. Isolated Verification Results

### 3.1 Frontend Isolated Checks (`scratch\batch13_isolated\frontend`)
- **Comparison (`next@15.5.29` candidate):**
  - `npm audit --json`: `2` remaining (`1` moderate `next` rollup, `1` high `node_modules/next/node_modules/postcss@8.4.31`); `0` critical.
  - `npx tsc --noEmit`: `0` errors; `node --test tests/sec010.test.mjs tests/sec013.test.mjs`: `14 passed, 0 failed`; `npm run build` (after `params` prop cleanup): **exit `0`** (`39/39` static pages, `Middleware 35.9 kB`).
- **Final Zero-Vulnerability Candidate (`next@16.5.1`):**
  - `npm audit --json`: **`0 vulnerabilities`** (`info: 0, low: 0, moderate: 0, high: 0, critical: 0, total: 0` across `155` packages).
  - `npx tsc --noEmit`: **exit `0` (`0` errors)**.
  - `node --test tests/sec010.test.mjs tests/sec013.test.mjs`: **`14 passed, 0 failed, 0 skipped`** (`976.86ms`).
  - `npm run build` (`next build`): **exit `0`** (`38/38` static pages generated, `ƒ Proxy (Middleware)` compiled cleanly).
  - **Isolated Live HTTP Route & Middleware Probe (`http://127.0.0.1:3014`, stopped immediately after):**
    - `/login` → `200` (`CSP`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`)
    - `/signup` → `200` (all security headers intact)
    - `/dashboard` → `307 Location: '/login?next=%2Fdashboard'` (`127.0.0.1` loopback origin preserved)
    - `/admin` → `307 Location: '/login?next=%2Fadmin'`
    - `/hr/requests/new` → `307 Location: '/login?next=%2Fhr%2Frequests%2Fnew'`
    - `/api/auth/session` (`GET`) → `405` (all security headers intact)
    - Port `3014` confirmed stopped cleanly afterward (`3014: False`).

### 3.2 Backend Isolated Venv Checks (`scratch\batch13_isolated\backend_venv`)
- **Installed closure:** `52` packages (`51` app/dev + `pip 26.3`); `0` `matplotlib`/`pandas`/`numpy`/`pillow` packages installed.
- **OSV Batch Security Scan (`https://api.osv.dev/v1/querybatch`):** **`0 vulnerabilities across all 52 packages` (`ISOLATED_OSV_VULNS: 0 []`)**.
- **Application Startup Import Check:** `import app.main` succeeded cleanly (`OpportunityAI API`, `OPENAPI_PATHS: 232`).
- **8-Suite Security & Regression Pytest Run (`backend_venv`):**
  - Command: `tests/test_security_batch11a_sec015_stage2a.py tests/test_security_batch4_sec009.py tests/test_portfolio_verification.py tests/test_security_batch8_sec013.py tests/test_security_batch9a_sec014a.py tests/test_security_batch1.py tests/test_security_batch1a.py tests/test_zero_paid_ai_compliance.py`
  - Result: **`85 passed, 0 failed, 0 skipped`** (`1` Starlette `httpx2` deprecation warning) in `53.88s`.

---

## 4. Remaining Vulnerabilities & Unresolved Compatibility Risks

1. **Live Workspace Still Unpatched Until Approved Deployment:** Live `D:\Opportunity\frontend` (`next@14.2.35`) and live `D:\Opportunity\backend\.venv` still carry the pre-Batch-13 advisories until an approved batch promotes the tested manifest changes and rebuilds/restarts services.
2. **Next.js `15.5.29` vs. `16.5.1` Trade-Off:**
   - Choosing **`next@15.5.29`** keeps `middleware.ts` & `skipMiddlewareUrlNormalize` non-deprecated and eliminates all `26` Next.js CVEs, but leaves nested `postcss@8.4.31` (`High`) unresolved.
   - Choosing **`next@16.5.1`** eliminates all `npm audit` vulnerabilities (`0`), requires updating the two dynamic route `{ params }` props cleanly (`useParams()` already in place), and emits 3 non-blocking deprecation warnings to address cleanly (`skipMiddlewareUrlNormalize` -> `skipProxyUrlNormalize`, `middleware.ts` -> `proxy.ts`, and future React 19 upgrade before Next 17; also `next build` updates `tsconfig.json` `jsx` to `react-jsx` + `.next/dev/types`). Note: full interactive browser QA (`login`/`signup`/`change-password` on a `next@16.5.1` isolated QA server with live backend) should run when promoting to live `D:\Opportunity`.
3. **Python Packaging Split (`fastapi==0.166.0`, `sqlalchemy==2.1.10`, `pytest==9.2.0`):** Tested `85/85` regression cases cleanly on Python `3.13.7`; remaining non-security domain pytest suites should run if/when upgrading live `.venv` from `requirements.lock`.

---

## 5. Migration Equivalence Matrix (`022` Live DB vs. `023`–`025` — Read-Only)

Full inspection of [`023_adaptive_teaching_and_understanding.py`](file:///D:/Opportunity/backend/alembic/versions/023_adaptive_teaching_and_understanding.py), [`024_practical_projects_and_student_portfolio.py`](file:///D:/Opportunity/backend/alembic/versions/024_practical_projects_and_student_portfolio.py), [`025_auth_token_revocation.py`](file:///D:/Opportunity/backend/alembic/versions/025_auth_token_revocation.py), a freshly migrated `024` SQLite DB, SQLAlchemy `Base.metadata`, and live `opportunity.db` (`?mode=ro`) established:

- **No Triggers, Data Transforms, or Backfills in `023`, `024`, or `025`:** All three revisions contain strictly `op.create_table` and `op.create_index` DDL operations (`LIVE_TRIGGERS == []`, `FRESH024_TRIGGERS == []`). No data backfill or data-transform step is skipped by stamping `024`.
- **Origin of `22` ORM-Only Tables:** Live `opportunity.db` holds `22` extra tables (`badges`, `candidate_*`, `college_license_packages`, `companies`, `entitlement_access_logs`, `hr_access_requests`, `job_postings`, `recruitment_*`, `shortlist_candidates`, `student_attempt_task_snapshots`, `student_pilot_feedback`, `student_recruitment_*`, `subscription_tiers`, `user_badges`, `user_subscriptions`), plus legacy `cohort_checkpoints.closed_at`. These match `Base.metadata` (`META_ONLY_TABLES_VS_ALEMBIC_024` minus `025`'s `user_token_states` & `revoked_tokens`), proving historical bootstrap invoked `Base.metadata.create_all()` instead of authoring Alembic revisions for Phases 3E–7 and Pilot feedback.
- **`025` Dependency Check:** Migration `025` (`user_token_states`, `revoked_tokens`) references only `users.id` (`ForeignKey("users.id", ondelete="CASCADE")`). It has **zero dependency** on any omitted SQL `server_default` or index difference in `023`/`024`.

| Migration & Table / Object | Table & Columns (Name/Type/NN/PK) | Named Indexes & Unique Constraints | Foreign Keys (`ondelete`) | SQL `server_default` (`dflt_value`) | Triggers / Data Backfills | Live Rows (`023`/`024`) | Verdict for Stamp `024` + Upgrade `025` |
|---|---|---|---|---|---|---|---|
| `023` · `concept_understanding_records` (`13` cols) | **PASS** | **PASS** (`uq_user_concept_understanding`) | **PASS** (`2` FKs) | **PASS** (`0` gaps) | **PASS** (`none`) | `36` | **PASS** |
| `023` · `understanding_attempt_history` (`9` cols) | **PASS** | **PASS** (`4` indexes) | **PASS** (`2` FKs) | **PASS** (`0` gaps) | **PASS** (`none`) | `0` | **PASS** |
| `023` · `student_misconceptions` (`10` cols) | **PASS** | **PASS** (`4` indexes) | **PASS** (`2` FKs) | **PASS** (`0` gaps) | **PASS** (`none`) | `0` | **PASS** |
| `023` · `spaced_review_items` (`11` cols) | **PASS** | **PASS** (`uq_user_concept_repetition` + `5` idx) | **PASS** (`2` FKs) | **GAP** (`2`: `interval_days`, `repetition_number` rely on ORM defaults) | **PASS** (`none`) | `0` | **GAP** *(ORM-safe; raw SQL inserts must supply values)* |
| `023` · `student_understanding_feedback` (`8` cols) | **PASS** | **PASS** (`3` indexes) | **PASS** (`2` FKs) | **PASS** (`0` gaps) | **PASS** (`none`) | `0` *(ORM schema check `PASS`)* | **PASS** |
| `024` · `project_templates` (`18` cols) | **PASS** | **GAP** (unique `uq_project_templates_slug` **PASS**; non-unique `ix_project_templates_slug` auto-merged with unique index) | **PASS** (`1` FK) | **GAP** (`5`: `difficulty_level`, `tier`, `version`, `test_suite_version`, `is_active`) | **PASS** (`none`) | `18` | **GAP** *(uniqueness intact; raw SQL inserts need explicit defaults)* |
| `024` · `student_projects` (`13` cols) | **PASS** | **PASS** (`3` indexes) | **PASS** (`2` FKs) | **GAP** (`3`: `status`, `current_milestone_index`, `workspace_version`) | **PASS** (`none`) | `18` | **GAP** *(ORM-safe)* |
| `024` · `project_milestone_attempts` (`18` cols) | **PASS** | **PASS** (`2` indexes) | **PASS** (`1` FK) | **GAP** (`11`: `milestone_type`, `passed`, `functional_score`, `rubric_score`, `hint_level_unlocked`, `hint_disqualified_for_cui`, `defect_*`, `is_infrastructure_failure`, `hidden_tests_*`) | **PASS** (`none`) | `0` | **GAP** *(ORM-safe)* |
| `024` · `project_cui_evidence_ledger` (`11` cols) | **PASS** | **PASS** (`uq_project_cui_ledger_entry` + `4` idx) | **PASS** (`2` FKs) | **GAP** (`1`: `hint_level`) | **PASS** (`none`) | `0` | **GAP** *(ORM-safe)* |
| `024` · `project_reviews` (`9` cols) | **PASS** | **PASS** (`4` indexes) | **PASS** (`3` FKs) | **GAP** (`1`: `review_type`) | **PASS** (`none`) | `0` | **GAP** *(ORM-safe)* |
| `024` · `project_credentials` (`15` cols) | **PASS** | **PASS** (`uq` PK + `2` indexes) | **PASS** (`1` FK) | **PASS** (`0` gaps) | **PASS** (`none`) | `18` | **PASS** |
| `024` · `project_credential_events` (`8` cols) | **PASS** | **PASS** (`uq` x2 + `2` indexes) | **PASS** (`2` FKs) | **PASS** (`0` gaps) | **PASS** (`none`) | `0` | **PASS** |
| `025` · `user_token_states` & `revoked_tokens` | **NOT APPLIED** *(absent in live DB)* | — | References `users.id` only (**PASS**) | — | **PASS** (`none`) | — | **Safe after `alembic stamp 024` + cold backup** |

---

## 6. Workspace Cleanup Recommendations *(Not Executed)*

1. **Confirmed Accidental Untracked Files (Safe to Delete When Approved):**
   - `D:\Opportunity\opportunity.db` (`0` bytes, CWD leftover; unused by `config.py`).
   - `D:\Opportunity\'` (`0` bytes), `D:\Opportunity\backend\2')` (`0` bytes).
   - `D:\Opportunity\PID` (`52` bytes; historical dead PIDs `12436` / `13652`).
2. **Git-Tracked Accidental Files (Require Explicit Git Removal Decision):**
   - `D:\Opportunity\backend\0])` (`0` bytes, tracked in Git).
   - `D:\Opportunity\backend\15).all()])` (`0` bytes, tracked in Git).
   - `D:\Opportunity\frontend\StatusCode` (`94` bytes, tracked in Git — preserved per instructions).
3. **Required Backups & Active Launcher Dependencies (NEVER Delete):**
   - `D:\Opportunity\backend\opportunity.db` (`88,674,304` bytes — canonical Main DB).
   - `D:\Opportunity\backend\backups\` (`40` backup DBs, `3.51 GB`) — preserve untouched.
   - `D:\Opportunity\backend\opportunity.db.bak` (`36,864` B) and `backend\opportunity_backup_pre_integrity_recovery_20261118_112257.db` (`64,253,952` B) — never delete; optionally relocate into `backend\backups\`.
   - `D:\Opportunity\scratch\acceptance_test_clone.db` (`88,645,632` B) and `scratch\pilot_pids.json` (`422` B) — actively referenced by `start_pilot_mode.*` and `stop_pilot_mode.*`.
4. **Unknown / Manual Confirmation Items:**
   - Remaining `~78` historical scripts/JSONs/Chrome profiles in `D:\Opportunity\scratch\` (`~285 MB` excluding `acceptance_test_clone.db`).
   - `D:\Opportunity\powershell.cmd`, `backend\powershell.cmd`, `frontend\powershell.cmd` (`71` B wrappers, `.gitignore:56`) — confirm whether local developer shell wrappers are still wanted.
   - Clean leading spaces on `.gitignore` lines `54`, `55`, `57`.

---

## 7. Rollback Instructions *(When Promoting Future Approved Batch)*

- **Frontend:** Restore original `frontend/package.json` (`"next": "^14.2.15"`), `frontend/package-lock.json` (`14.2.35`), and the two `{ params }` props via `git checkout -- frontend/package.json frontend/package-lock.json` (in an approved deployment window), followed by `npm ci` and `npm run build`.
- **Backend Dependencies:** Keep existing `D:\Opportunity\backend\.venv` untouched or build side-by-side venvs (`venv_sec016`) so switching interpreter paths reverts instantly; restore `requirements.txt` cleanly.
- **Database Stamp / `025`:** Before ever stamping `024` and upgrading to `025` on live `opportunity.db`, create a verified cold copy (matched SHA-256) in `backend\backups\`. Rollback restores the cold backup file directly or runs `alembic downgrade 024_practical_projects_and_student_portfolio` + `alembic stamp 022_add_profile_degree_duration_and_semester`.

---

## 8. Explicit List of Actions NOT Performed

- **Did NOT** modify `D:\Opportunity\backend\opportunity.db` or run `alembic stamp`/`upgrade` on it.
- **Did NOT** touch `D:\Opportunity-Pilot`, `pilot_live.db`, or ports `8001`/`3001`.
- **Did NOT** modify live `D:\Opportunity\frontend\package.json`, `package-lock.json`, `node_modules`, `.next`, or source files.
- **Did NOT** modify live `D:\Opportunity\backend\requirements.txt` or `D:\Opportunity\backend\.venv`.
- **Did NOT** delete, rename, or move any workspace artifacts (`0])`, `15).all()])`, `StatusCode`, `PID`, `opportunity.db` root, `.bak` files, `scratch/`).
- **Did NOT** run Git `reset`, `clean`, `commit`, `push`, `pull`, or `merge`.
- **Did NOT** stop or restart live Main services (`8000`, `3000`); isolated `3014` probe was stopped cleanly.

---

## 9. Final Live Integrity Verification

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes *(unchanged)*
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** *(unchanged)*
  - `PRAGMA integrity_check`: **`[('ok',)]`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`**
- **Git State:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (`265` existing dirty/untracked entries preserved; `package.json` still `"^14.2.15"`, `requirements.txt` still unchanged).
- **Safety Flags & Live Ports:** `ENVIRONMENT=development`, `AI_MOCK_MODE=True`, `ALLOW_UNSAFE_HOST_EXECUTION=False`; ports `8000: True`, `3000: True`, `8001: True`, `3001: True` (`3014: False`); zero secrets printed.
- **Pilot Database (`D:\Opportunity-Pilot\backend\pilot_live.db`):**
  - Size: **`8,290,304`** bytes *(unchanged)*
  - SHA-256: **`F4C18DD5268E36E6D901C3444CFEFA84F1C39773B0C1EB94233664A6EF183C9B`** *(unchanged)*
  - `LastWriteTime`: **`08-12-2026 14:51:59`** *(unchanged)*.

**Stopped cleanly after producing this report. Awaiting explicit approval to apply dependency updates, workspace cleanup, or live migrations.**
