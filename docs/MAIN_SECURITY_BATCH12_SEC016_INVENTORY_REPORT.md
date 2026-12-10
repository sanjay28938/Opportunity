# OpportunityAI Main — SEC-016 Read-Only Inventory & Reconciliation Report

**Scope:** Strictly Read-Only `SEC-016` Inventory (`D:\Opportunity` Main only; zero file deletions, zero renames, zero lockfile/manifest edits, zero `.venv` installs/upgrades, zero live DB stamp/migration, zero Pilot changes, zero Git history mutations)  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  
**Date:** 2026-12-09

---

## 1. Scope A — Workspace Artifact Inventory & Classification

All candidate workspace artifacts were inspected for size, Git tracking/ignore state, and references across source code, scripts, and tests (`D:\Opportunity`). **No files were deleted or renamed.**

| Artifact Path (`D:\Opportunity\...`) | Size (Bytes) | Git State | References Found | Classification | Proposed Later Action *(Approval Required)* |
|---|---|---|---|---|---|
| `backend\opportunity.db` | `88,674,304` | Ignored (`.gitignore:37 *.db`) | Canonical Main DB (`Settings.resolved_database_url`) | **Required / User Data** | **Preserve untouched** |
| `backend\opportunity.db.bak` | `36,864` | Ignored (`.gitignore:58 *.bak`) | Referenced only in SEC-014A protected filename guard (`config.py:70`) | **Backup** | **Never delete**; optionally relocate to `backend\backups\` |
| `backend\opportunity_backup_pre_integrity_recovery_20261118_112257.db` | `64,253,952` | Ignored (`*.db`) | None | **Backup** | **Never delete**; optionally relocate to `backend\backups\` |
| `backend\backups\` (`40` DB files) | `3,511,427,072` | Untracked dir | Includes `opportunity_pre_sec_batch1_20261208_220217.db` (`88,674,304` B) | **Backup** | **Preserve untouched** |
| `opportunity.db` *(repo root)* | `0` | Ignored (`*.db`) | None (`config.py:resolved_database_url` anchors relative paths to `backend/`) | **Accidental** *(empty CWD leftover)* | Safe to delete after confirming zero active processes/scripts target root |
| `'` *(repo root)* | `0` | Untracked | None (shell quoting accident) | **Accidental** | Safe to delete |
| `backend\2')` | `0` | Untracked | None (shell snippet accident) | **Accidental** | Safe to delete |
| `backend\0])` | `0` | **Git-tracked** (`git ls-files`) | None (shell snippet accident) | **Accidental + Git-tracked** | `git rm --cached` + delete only with explicit Git cleanup approval |
| `backend\15).all()])` | `0` | **Git-tracked** (`git ls-files`) | None (shell snippet accident) | **Accidental + Git-tracked** | `git rm --cached` + delete only with explicit Git cleanup approval |
| `frontend\StatusCode` (`94` B HTTP check log) | `94` | **Git-tracked** (`git ls-files`) | None | **Accidental + Git-tracked** | **Preserve as tracked** unless explicit Git cleanup approved |
| `PID` (`Port 8001 - 12436 / Port 3001 - 13652`) | `52` | Untracked | None (`tasklist` confirms `12436` & `13652` dead; `start_pilot_mode.ps1` uses `scratch\pilot_pids.json`) | **Generated / Stale** | Safe to delete once verified unneeded |
| `powershell.cmd`, `backend\powershell.cmd`, `frontend\powershell.cmd` | `71` each | Ignored (`.gitignore:56`) | None in code | **Generated / Local Wrapper** | Keep ignored or delete if unneeded for local Windows tooling |
| `scratch\` (`80+` items) | `373,598,124` | Untracked dir | **Active references:** `start_pilot_mode.bat`/`.ps1` & `stop_pilot_mode.ps1` use `scratch\acceptance_test_clone.db` (`88,645,632` B) & `scratch\pilot_pids.json` (`422` B) | **Mixed Required Launcher + Old Scratch** | **Do NOT delete `scratch/`** wholesale; isolate/archive only unused scripts separately from `acceptance_test_clone.db` & `pilot_pids.json` |

*(Minor `.gitignore` note: lines `54`, `55`, `57` contain leading whitespace (`  *.bak`, `  .env.local`, `  .env.*.local`) duplicated cleanly on lines `58`–`60`.)*

---

## 2. Scope B — Backend Dependency Reproducibility Audit (`Python 3.13.7`)

### 2.1 AST Import Scan vs. `backend/requirements.txt` (`12` Declared Entries / `63` Installed `.venv` Packages)
- **`app/` direct third-party imports (`8` modules):** `bcrypt`, `fastapi`, `google` (`google-genai`), `jwt` (`PyJWT`), `pydantic`, `pydantic_settings`, **`rfc8785`**, `sqlalchemy`.
- **`alembic/` imports:** `alembic`, `sqlalchemy`.
- **`tests/` & CLI runtime additions:** `pytest`, `httpx` (already listed in `requirements.txt`), `uvicorn[standard]`, `email-validator`.
- **Missing Dependency Bug Confirmed (`rfc8785`):**
  - [`backend/app/services/portfolio_verification_service.py:8`](file:///D:/Opportunity/backend/app/services/portfolio_verification_service.py#L8) imports `rfc8785` unconditionally at startup (`main.py` -> `portfolio` router).
  - `rfc8785==0.1.4` is installed in `.venv` (`requires=[]` for runtime — only dev/doc/lint optional extras), yet **`rfc8785` is completely absent from `backend/requirements.txt`**. A fresh install from `requirements.txt` will fail startup with `ModuleNotFoundError`.
- **Extraneous `.venv` Packages Identified (`~11` data-viz packages):** `matplotlib==3.11.2`, `pandas==3.1.1`, `numpy==2.5.5`, `pillow==13.0.0`, `contourpy==1.4.0`, `cycler==0.12.1`, `fonttools==4.68.0`, `kiwisolver==1.5.1`, `pyparsing==3.3.3`, `python-dateutil==4.0.0`, `tzdata==2026.6`, plus `requests==2.34.2` / `pip==26.2.2`. None of the `matplotlib`/`pandas`/`numpy`/`pillow` stack is imported by `app/`, `alembic/`, `scripts/`, or `tests/` (`0` imports) and **must NOT be blindly frozen** into the production lockfile.

### 2.2 Proposed Reproducible Pinning & Lock Strategy *(Design Only)*
1. **Separate Direct Manifest vs. Clean Lockfile:**
   - **Direct `backend/requirements.txt`** (add `rfc8785==0.1.4`, bound `google-genai>=2.33.0,<3.0.0`, and align compatible lower/upper bounds matching tested versions):
     ```text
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
     pytest>=8.4.2,<9.0.0
     httpx>=0.28.1,<1.0.0
     ```
     *(Optionally move `pytest` & `httpx` to `requirements-dev.txt`, keeping `httpx` in prod only if future runtime calls require it; today `httpx` is used by Starlette `TestClient`.)*
   - **Pinned `backend/requirements.lock`:** Build cleanly from `requirements.txt` in a fresh isolated venv (`pip freeze` or `pip-compile --generate-hashes`) so transitive dependencies are deterministically pinned without pulling `matplotlib`/`pandas`/`pillow` bloat from the local `.venv`.
   - **Compatibility Preserved:** Keeps exact verified versions (`fastapi==0.162.0`, `starlette==1.10.0`, `pydantic==2.14.1`, `pydantic-settings==2.16.1`, `SQLAlchemy==2.1.6`, `alembic==1.20.1`, `bcrypt==4.3.0`, `PyJWT==2.15.1`, `rfc8785==0.1.4`, `google-genai==2.33.0`, `uvicorn==0.54.0`).

---

## 3. Scope C — Frontend Dependency Inspection (`frontend/`)

- **`package.json` vs. `package-lock.json` (`lockfileVersion: 3`, `117` packages total: `24` prod, `85` dev, `10` optional):**
  - All `13` direct `dependencies` and `devDependencies` match their semver ranges cleanly (`clsx@^2.1.1 -> 2.1.1`, `lucide-react@^0.453.0 -> 0.453.0`, **`next@^14.2.15 -> 14.2.35`**, `react@^18.3.1 -> 18.3.1`, `react-dom@^18.3.1 -> 18.3.1`, `tailwind-merge@^2.5.4 -> 2.6.1`, `typescript@^5.6.3 -> 5.9.3`, `tailwindcss@^3.4.14 -> 3.4.19`, `postcss@^8.4.47 -> 8.5.31`, `autoprefixer@^10.4.20 -> 10.6.1`, `@types/node@^20.17.0 -> 20.19.43`, `@types/react@^18.3.12 -> 18.3.31`, `@types/react-dom@^18.3.1 -> 18.3.7`).
  - **`0`** deprecated packages flagged in `package-lock.json` metadata.
  - **Bundled Transitive Vulnerability Finding (via isolated online audit below):**
    - `next@14.2.35` is affected by **`1` Critical** advisory cluster (`<=16.3.0-preview.10`, including Windows RCE, SSRF, DoS, cache poisoning, middleware/proxy redirect bypass, Image Optimizer flaws).
    - Next.js bundles nested `node_modules/next/node_modules/postcss@8.4.31` (flagged **High** for `<=8.5.22`), even though top-level `node_modules/postcss` is `8.5.31`.
  - **Upgrade Compatibility Note:** Updating `next` across major versions (`15`/`16`) impacts React 18 / App Router APIs (`next.config.mjs`, async request APIs) and requires an isolated clone build & SEC-013 browser regression pass before changing `package.json`/`package-lock.json`.

---

## 4. Scope D — Database Migration Discrepancy Analysis (`022` vs. `023`/`024`)

Built ephemeral SQLite schemas in `scratch/` comparing **`opportunity.db` (`?mode=ro`)** against **(a)** fresh `alembic upgrade 024_practical_projects_and_student_portfolio` and **(b)** SQLAlchemy `Base.metadata.create_all()`:

1. **Structural Equivalence Across `023` & `024`:**
   - `ALEMBIC_024_ONLY_TABLES_VS_LIVE == []`: **`0` missing tables** from `001`–`024`.
   - All `4` tables from `023` (`concept_understanding_records` [`36` rows], `understanding_attempt_history` [`0`], `student_misconceptions` [`0`], `spaced_review_items` [`0`]) and all `7` tables from `024` (`project_templates` [`18` rows], `student_projects` [`18` rows], `project_milestone_attempts` [`0`], `project_cui_evidence_ledger` [`0`], `project_reviews` [`0`], `project_credentials` [`18` rows], `project_credential_events` [`0`]) exist in `opportunity.db` with **identical column names, SQL types, `NOT NULL` flags, PKs, and foreign keys**.
2. **Exact Origin & DDL Differences Explained:**
   - `LIVE_ONLY_TABLES_VS_ALEMBIC_024` (`22` tables: `badges`, `candidate_*`, `college_license_packages`, `companies`, `entitlement_access_logs`, `hr_access_requests`, `job_postings`, `recruitment_*`, `shortlist_candidates`, `student_attempt_task_snapshots`, `student_pilot_feedback`, `student_recruitment_*`, `subscription_tiers`, `user_badges`, `user_subscriptions`) matches `META_ONLY_TABLES_VS_ALEMBIC_024` (`24` tables minus `025`'s `user_token_states` and `revoked_tokens`), proving historical dev bootstrap ran **`Base.metadata.create_all()`** instead of Alembic for `023`–`024` and subsequent domain tables.
   - Because `create_all()` omits SQL `server_default` unless declared in ORM models, `23` NOT NULL columns across `6` tables (`project_cui_evidence_ledger` [`1`], `project_milestone_attempts` [`11`], `project_reviews` [`1`], `project_templates` [`5`], `spaced_review_items` [`2`], `student_projects` [`3`]) lack SQLite `dflt_value` literals (`None` vs Alembic `'0'`, `'PEER'`, `'v1.0.0'`, etc.), and `project_templates` lacks a redundant non-unique index on `(slug,)` while preserving uniqueness via `uq_project_templates_slug`.
   - Outside `023`/`024`, ORM diff (`LIVE_VS_META_SHARED_COL_DIFFS`) shows only `cohort_checkpoints.closed_at` (legacy column absent from model) and `TEXT`/`TIMESTAMP`/`PK nullability` minor type variations on `student_attempt_task_snapshots` and `student_pilot_feedback`.
3. **Migration Reconciliation Verdict:**
   - Live `opportunity.db` is **structurally compatible with `024_practical_projects_and_student_portfolio`** for ORM operations and Alembic `025` (`user_token_states`, `revoked_tokens`).
   - Direct `alembic upgrade head` from `022` fails cleanly (`table already exists`); an approved maintenance window (with cold backup) must run `alembic stamp 024_practical_projects_and_student_portfolio` followed by `alembic upgrade head` (`025`). Optionally generate a baseline/normalization migration afterward for the `22` ORM-only tables if Postgres/clean-deploy reproducibility via Alembic-only is desired.

---

## 5. Scope E — Security Vulnerability Scan Results (Read-Only / Isolated)

1. **Frontend `npm audit`:**
   - `npm audit --offline --json` (`D:\Opportunity\frontend`): `0` reported vulnerabilities (local cache only — incomplete visibility).
   - **Online `npm audit --json` in isolated `scratch\fe_audit\` copy:** **Succeeded (`rc=1`)**, reporting **`2` vulnerabilities (`1` Critical, `1` High)** across `117` packages:
     - **`next@14.2.35`** — **Critical** (advisories covering Windows RCE, SSRF, DoS, middleware/proxy redirect bypass, cache poisoning, Image Optimizer issues; range `<=16.3.0-preview.10`).
     - **`postcss@8.4.31`** (nested under `node_modules/next/node_modules/postcss`) — **High** (range `<=8.5.22`; top-level `postcss@8.5.31` is unaffected).
2. **Backend `pip-audit` / Free Public OSV Scan:**
   - `pip-audit` CLI is **NOT installed** in `.venv` (`PIP_AUDIT_INSTALLED: False`); not installed per safety rules.
   - Read-only batch query to `https://api.osv.dev/v1/querybatch` across all `63` installed `.venv` distributions **succeeded** (`OSV_ONLINE_REACHABLE: True`), reporting **`4` packages with advisories** (none are directly pinned security bugs in app business logic; `pytest` is dev/test-only and the other three are transitive dependencies):
     - `dnspython==2.9.0` (`GHSA-vvf4-9x63-8xvv`, transitive via `email-validator`)
     - `opentelemetry-api==1.45.1` (`GHSA-mf5v-w3w3-f6cg`, transitive via `fastapi`)
     - `pyasn1==0.6.4` (`GHSA-2qm8-x737-gmw5`, `GHSA-9m75-vc3g-4x39`, `GHSA-fm9c-5rcf-2q5p`, `GHSA-mm57-4v3p-rchx`, transitive via `pyasn1-modules`/`google-auth`)
     - `pytest==8.4.2` (`GHSA-6w46-j5rx-g56g`, `PYSEC-2026-1845`, dev/test runner)

---

## 6. Integrity Confirmation

- **Main Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: **`88,674,304`** bytes (unchanged)
  - SHA-256: **`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`** (unchanged)
  - `PRAGMA integrity_check`: **`[('ok',)]`**
  - `alembic_version`: **`[('022_add_profile_degree_duration_and_semester',)]`**
- **Git State:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (preserved; zero deletions, zero `.venv` installs, zero lockfile edits).
- **Flags, Live Ports & Pilot Isolation:** `ENVIRONMENT=development`, `AI_MOCK_MODE=True`, `ALLOW_UNSAFE_HOST_EXECUTION=False`; ports `8000: True`, `3000: True`, `8001: True`, `3001: True`; Pilot DB untouched ([pilot_live.db](file:///D:/Opportunity-Pilot/backend/pilot_live.db) `8,290,304` bytes, `08-12-2026 14:51:59`).

**Stopped cleanly after read-only inventory. Awaiting explicit approval before implementing workspace cleanup, `requirements.txt`/`requirements.lock`, Next.js/package updates, or DB stamp/migration actions.**
