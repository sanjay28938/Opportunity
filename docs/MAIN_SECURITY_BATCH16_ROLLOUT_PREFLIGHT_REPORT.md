# OpportunityAI Main — Batch 16: Controlled Security Rollout Preflight Report

**Target Workspace:** `D:\Opportunity`  
**Verified Candidate Source:** `C:\Users\sanju\.gemini\antigravity\brain\dba80155-88b1-4ac2-8989-a6bba5ae8cc8\scratch\batch14_candidate`  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` *(265 pre-existing dirty/untracked entries preserved prior to this report)*  
**Date:** 2026-12-09  

> **Preflight Stop Boundary Maintained:** Zero candidate files were promoted into `D:\Opportunity`, zero live database migrations were run, zero accounts were deactivated, zero workspace files were deleted, zero secrets were printed/modified, zero services were restarted, and `D:\Opportunity-Pilot` remains untouched.

---

## 1. Baseline Environment & Integrity Verification

| Asset / Check | Verified Preflight State |
|---|---|
| **Live Main DB** | [`D:\Opportunity\backend\opportunity.db`](file:///D:/Opportunity/backend/opportunity.db) — Size: `88,674,304` bytes · SHA-256: `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1` · `PRAGMA integrity_check: [('ok',)]` · `alembic_version: [('022_add_profile_degree_duration_and_semester',)]` |
| **Live Pilot DB** | [`D:\Opportunity-Pilot\backend\pilot_live.db`](file:///D:/Opportunity-Pilot/backend/pilot_live.db) — Size: `8,290,304` bytes · SHA-256: `f4c18dd5268e36e6d901c3444cfefa84f1c39773b0c1eb94233664a6ef183c9b` · `PRAGMA integrity_check: [('ok',)]` · mtime `1796721719.4281466` |
| **Git Working Tree** | Branch `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (`265` dirty/untracked entries preserved) |
| **Service Ports** | `8000: True` (Main API), `3000: True` (Main Frontend), `8001: True` (Pilot API), `3001: True` (Pilot Frontend), `18014: False`, `13014: False` |
| **Backend Flags (`.env`)** | `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False` |
| **Live Package State** | Live `frontend/package.json` = `"next": "^14.2.15"` (`14.2.35`); live `backend/requirements.txt` omits `rfc8785`. |

---

## 2. Exact Candidate-to-Live Promotion Manifest

Full file-by-file comparison between `batch14_candidate` and `D:\Opportunity` (`frontend` excluding `node_modules`/`.next`/`tsconfig.tsbuildinfo`/`.env.local`/`StatusCode`/`powershell.cmd`; `backend` excluding `.venv`/`.pytest_cache`/`__pycache__`/`backups`/`logs`/`throttle_data`/`.runtime`/`.env`/SQLite files/accidental artifacts) identified **exactly `10` differing files** (`6` frontend, `4` backend) and **`0` conflicting unrelated user modifications**:

| # | Candidate Source (`batch14_candidate\...`) | Live Destination (`D:\Opportunity\...`) | Live SHA-256 | Candidate SHA-256 | Destination Git Status vs `HEAD` | Promotion Verdict |
|---|---|---|---|---|---|---|
| **1** | `frontend\package.json` | [`frontend\package.json`](file:///D:/Opportunity/frontend/package.json) | `abc66ca6a99e0497658263ae4bfab18985158525af3eff7fc99fd6a9c07e43a4` | `aed7ab77910474d9521d40b1b849cf79c9e59e955b5091b73d2dfffaaa915ce9` | `clean/unmodified_vs_HEAD` | **SAFE** (`"next": "16.5.1"`, bundles `postcss@8.5.23`) |
| **2** | `frontend\package-lock.json` | [`frontend\package-lock.json`](file:///D:/Opportunity/frontend/package-lock.json) | `7d675fbcb7628000bf8dbec1fb8864dc24d951fa88ba9f22d48520177fdef87c` | `b99d7fb8e0acccc1f259f1b0750857a298a98f7feab3c56a32ef2e13ac4f3f30` | `clean/unmodified_vs_HEAD` | **SAFE** (`npm ci` lockfile for `next@16.5.1`) |
| **3** | `frontend\src\app\hr\candidates\[id]\page.tsx` | [`frontend\src\app\hr\candidates\[id]\page.tsx`](file:///D:/Opportunity/frontend/src/app/hr/candidates/[id]/page.tsx) | `2611abad98a2792c3c8c83e75c01e8ebbd12920452e68be92d4af44d31816043` | `ae414783744bec7a8b0ab6201ba089fd4705a225a63991ceaa149822f41d2d84` | `clean/unmodified_vs_HEAD` | **SAFE** (removes unused optional `params` prop; uses `useParams()`) |
| **4** | `frontend\src\app\hr\requests\[id]\page.tsx` | [`frontend\src\app\hr\requests\[id]\page.tsx`](file:///D:/Opportunity/frontend/src/app/hr/requests/[id]/page.tsx) | `f1bb62255018e2de74924fbdff1b7c207a38703c14b44ea9a94ab74c909e4478` | `42b45378f34cf91cd66c458c43cc0f0431a7f21a0efdc2f769232759781aadfb` | `clean/unmodified_vs_HEAD` | **SAFE** (removes unused optional `params` prop; uses `useParams()`) |
| **5** | `frontend\tsconfig.json` | [`frontend\tsconfig.json`](file:///D:/Opportunity/frontend/tsconfig.json) | `53f96418e60724de8c624de8d7d1b549f64a6c34a5f40f07a7596af4380c92f6` | `5f1263b73f021d62d4ced3745280621902f2688ffacdb6f0538123267ece5238` | `clean/unmodified_vs_HEAD` | **SAFE / Auto-Regenerated** (`next build` sets `jsx: react-jsx`, `.next/dev/types/**/*.ts`) |
| **6** | `frontend\next-env.d.ts` | [`frontend\next-env.d.ts`](file:///D:/Opportunity/frontend/next-env.d.ts) | `e462a655754db9df18b4a657454a7b6a88717ffded4e89403b2b3a47c6603fc3` | `1b59d4c6b83807db275d43f3cf2cc8e9323f465fab764eea091cc5becd5bad37` | `clean/unmodified_vs_HEAD` | **SAFE / Auto-Regenerated** (`next build` Next 16 type refs) |
| **7** | `backend\requirements.txt` | [`backend\requirements.txt`](file:///D:/Opportunity/backend/requirements.txt) | `93235017212bfd5864df4fa4776f510e145a73e94e6a3d0cc395316a583abf48` | `511c2580841b9f02db10536b1add78ae0693b6455a2ed1870ec89fa5ab7aa74d` | `clean/unmodified_vs_HEAD` | **SAFE** (adds `rfc8785==0.1.4` + OSV transitive floors) |
| **8** | `backend\requirements-dev.txt` | `D:\Opportunity\backend\requirements-dev.txt` *(new)* | `null` *(new file)* | `0131d0a763c370b81d4e76735e9b76154d54ba9058c9573137c8f7743adccad5` | `new_untracked` | **SAFE** (adds `-r requirements.txt`, `pytest>=9.0.3`, `httpx>=0.28.1`) |
| **9** | `backend\requirements.lock` | `D:\Opportunity\backend\requirements.lock` *(new)* | `null` *(new file)* | `52ca118e1c6953d504976dcbe4edf47145bd64c07cc20ec229d47a451cfae6e0` | `new_untracked` | **SAFE** (`51` pinned app/dev packages) |
| **10** | `backend\tests\test_part_a_portals.py` | [`backend\tests\test_part_a_portals.py`](file:///D:/Opportunity/backend/tests/test_part_a_portals.py) | `7b2ff323578eab83677eb70567031de20680dfa0d8c4dd6e8c8f89bd9b6552aa` | `4c003f38f4e9e2f79af3690fb56e31a16e75f5d824a2adaeaf25dd37a93dde15` | `clean/unmodified_vs_HEAD` | **SAFE** (aligns `L150-217` with `SEC-009` `401` token revocation; re-logins to verify `must_change_password=False`) |

**Conflict & Unrelated Work Conclusion (Task 9):** **YES — all `10` candidate files can be promoted without overwriting any unrelated user work**, because every existing destination file matches `HEAD` cleanly (`0` conflicts with the `265` pre-existing modified/untracked files) and the remaining `2` files are brand-new backend manifests.

### Protected Files & Directories (NEVER Overwrite or Delete During Rollout)
- `D:\Opportunity\backend\.env` & `D:\Opportunity\frontend\.env.local` (live runtime config; only manually add missing prod secrets when deploying publicly)
- `D:\Opportunity\backend\opportunity.db`, `opportunity.db.bak`, `opportunity_backup_pre_integrity_recovery_20261118_112257.db`, `backend\backups\*`
- `D:\Opportunity\scratch\acceptance_test_clone.db` & `scratch\pilot_pids.json` (actively used by Pilot scripts)
- `D:\Opportunity\frontend\StatusCode` (Git-tracked until separately approved), `D:\Opportunity\.gitignore` (keep existing `*.db-wal`/`*.db-shm`/`.runtime/` rules)
- All `265` existing dirty/untracked files in `D:\Opportunity` (remediation code & reports from Batches 1–15, R-09..R-15).

---

## 3. Cold-Backup & Rollback Procedures *(Approved Window Only)*

### 3.1 Pre-Rollout Cold Backup Commands (`D:\Opportunity`, Main Backend `8000` Stopped First)
```powershell
# 1. Stop ONLY Main services (leave Pilot 8001/3001 running untouched), then verify port 8000/3000 closed.
$ts = Get-Date -Format "yyyyMMdd_HHmmss"
$srcDb = "D:\Opportunity\backend\opportunity.db"
$bakDb = "D:\Opportunity\backend\backups\opportunity_pre_batch16_rollout_$ts.db"
Copy-Item -Path $srcDb -Destination $bakDb -ErrorAction Stop

# 2. Verify SHA-256 equality & SQLite integrity
& 'D:\Opportunity\backend\.venv\Scripts\python.exe' -c @"
import hashlib, sqlite3
def sha(p):
    h=hashlib.sha256()
    with open(p,'rb') as f:
        for b in iter(lambda: f.read(1048576), b''): h.update(b)
    return h.hexdigest()
assert sha(r'$srcDb') == sha(r'$bakDb'), 'Cold backup hash mismatch!'
c = sqlite3.connect(r'file:$bakDb?mode=ro', uri=True)
assert c.execute('PRAGMA integrity_check').fetchall() == [('ok',)]
print('COLD_BACKUP_VERIFIED:', sha(r'$bakDb'))
"@
```
Also back up the pre-promotion code snapshot of the `8` overwritten files into a non-repo backup folder (`%TEMP%\opp_pre_rollout_files_$ts`) before copying candidate files, plus keep `D:\Opportunity\backend\.venv` intact (or build `D:\Opportunity\backend\.venv_sec016` side-by-side first!).

### 3.2 Rollback Procedure
- **Database Rollback:** Stop Main backend (`8000`), copy `$bakDb` over `D:\Opportunity\backend\opportunity.db`, verify `SHA-256` equals pre-rollout hash (`248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1`) and `alembic_version == 022_add_profile_degree_duration_and_semester`, then restart backend. *(If already past `025` and preserving newer rows isn't needed, cold-backup restore is cleaner than `alembic downgrade` + `stamp`.)*
- **SEC-015 Account Rollback:** `python scripts/cleanup_sec015_admin_sprawl.py --database-url sqlite:///D:/Opportunity/backend/opportunity.db --rollback <manifest_json>` (restores exact `is_active` and `token_version` + logs `sec015_admin_sprawl_rollback` in `audit_logs`).
- **Code/Dependency Rollback:** Restore the `8` overwritten files from `%TEMP%\opp_pre_rollout_files_$ts` (or `git checkout -- <exact 8 paths>` — never run `git reset --hard`), delete the `2` new manifest files if reverting, run `npm ci` + `npm run build` in `frontend/`, and point back to original `.venv`.

---

## 4. Migration `025` Execution Plan & Schema Discrepancy Checklist

### 4.1 Why `alembic_version` Reports `022` While `023`–`024` Exist
Read-only comparison confirms live `opportunity.db` was previously initialized with `Base.metadata.create_all()` instead of running revisions `023` & `024`:
- All `12` tables across `023` (`5` tables) & `024` (`7` tables) exist with matching column names, SQL types, `NOT NULL` constraints, PKs, FKs, and unique constraints (plus `22` subsequent domain tables outside Alembic).
- **Zero triggers, data backfills, or data transformations** exist in `023`, `024`, or `025`.
- **Known Differences:** `23` `NOT NULL` columns across `6` tables (`spaced_review_items` [`2`], `project_templates` [`5`], `student_projects` [`3`], `project_milestone_attempts` [`11`], `project_cui_evidence_ledger` [`1`], `project_reviews` [`1`]) lack SQL-level `DEFAULT` literals (`dflt_value=None`; handled by SQLAlchemy ORM defaults — raw SQL `INSERT`s omitting those columns will fail `NOT NULL`), `project_templates` merged non-unique `ix_project_templates_slug` into `uq_project_templates_slug`, and `6` pre-existing orphaned `task_hints` rows (`1679..1684 -> day_tasks`) exist in `opportunity.db`.

### 4.2 Pre-Stamp Verification Checklist & Execution Steps *(Wait for Approval)*
1. Run read-only schema precondition check confirming:
   - `alembic_version == [('022_add_profile_degree_duration_and_semester',)]`
   - All `12` tables of `023` & `024` exist (`0` missing)
   - `user_token_states` and `revoked_tokens` do **not** already exist
   - `PRAGMA integrity_check == [('ok',)]` and cold backup SHA-256 verified.
2. Execute migration sequence strictly in `D:\Opportunity\backend`:
   ```powershell
   & 'D:\Opportunity\backend\.venv\Scripts\python.exe' -m alembic stamp 024_practical_projects_and_student_portfolio
   & 'D:\Opportunity\backend\.venv\Scripts\python.exe' -m alembic upgrade 025_auth_token_revocation
   ```
3. Post-upgrade verification: confirm `alembic_version == [('025_auth_token_revocation',)]`, `user_token_states` & `revoked_tokens` schemas/indexes/FKs match migration `025`, row counts unchanged (`users=113`, `profiles=52`, `student_projects=18`, `project_credentials=18`, `concept_understanding_records=36`, `audit_logs=127`), and `PRAGMA integrity_check == [('ok',)]`.

---

## 5. Reversible `SEC-015` Admin Cleanup Dry-Run Results

Executed `scripts/cleanup_sec015_admin_sprawl.py --dry-run` against the SHA-256-matched cold copy (zero live DB writes; `UID=5` protected; `UID=11` excluded pending human decision):

- **Dry-Run JSON Output Summary:** `total_head_admins: 24`, `targets_count: 22`, `preserved_ids: [5]` (`admin@opportunityai.com`), `uncertain_human_review: [{"id": 11, "email": "admin@opportunity.ai", "reason": "Seeded demo head_admin account (audit_logs=18); requires explicit human confirmation (--include-uid) before deactivation."}]`, `remaining_active_after_apply: 2`.
- **Proposed `22` Confirmed Test Accounts (`is_active=True` → `False`, `token_version += 1`):**
  - `22` (`admin_1795010165@opportunity.ai`), `25` (`admin_1795010982@opportunity.ai`), `28` (`admin_1795011012@opportunity.ai`), `31` (`admin_1795011080@opportunity.ai`), `35` (`admin_1795011127@opportunity.ai`), `39` (`admin_1795011363@opportunity.ai`), `52` (`admin_1dd8d1@opportunity.internal`, `Head Administrator`), `53` (`admin_1795017178@opportunity.ai`), `58` (`admin_1795025098@opportunity.ai`), `62` (`admin_1795025191@opportunity.ai`), `66` (`admin_1795025287@opportunity.ai`), `70` (`admin_1795025364@opportunity.ai`), `74` (`admin_1795025594@opportunity.ai`), `78` (`admin_1795200212@opportunity.ai`), `82` (`admin_1795201636@opportunity.ai`), `86` (`admin_1795202084@opportunity.ai`), `90` (`admin_1795202613@opportunity.ai`), `94` (`admin_1795204049@opportunity.ai`), `98` (`admin_1795248853@opportunity.ai`), `102` (`admin_1795370109@opportunity.ai`), `106` (`admin_1795377679@opportunity.ai`), `110` (`admin_1795381183@opportunity.ai`).
- **Approved Execution Command *(Run ONLY AFTER Migration `025`)*:**
  `python scripts/cleanup_sec015_admin_sprawl.py --database-url sqlite:///D:/Opportunity/backend/opportunity.db --apply --manifest-out D:/Opportunity/backend/backups/sec015_cleanup_manifest.json` *(add `--include-uid 11` only if human reviewer approves deactivating demo `ID=11`)*.
- **Synthetic Credentials Preserved:** All `18` `k1` `project_credentials` remain intact (`14` resumes & `21` shortlists reference them; runtime fails closed via keyring checks).

---

## 6. Production Secret & Configuration Checklist *(No Secrets Generated or Printed)*

When configuring `production` / `staging` in `D:\Opportunity\backend\.env` (via out-of-band operator secret injection):
1. Set `ENVIRONMENT=production` (or `staging`) and `ALLOW_UNSAFE_HOST_EXECUTION=false`. Set `AI_MOCK_MODE` deliberately per deployment policy (`true` while offline/mocking; `false` only with configured Gemini quota).
2. Configure **distinct, high-entropy** values (`>= 32` characters, `>= 10` distinct characters, non-placeholder) for each cryptographic purpose:
   - `SECRET_KEY` (HS256 JWT signing only)
   - `CREDENTIAL_SIGNING_KEY` (active `k2026_cred_v2` HMAC-SHA256 credential signing; must NOT equal `SECRET_KEY`)
   - `CHALLENGE_SIGNING_KEY` (spaced-review challenge HMAC signing; must NOT equal `SECRET_KEY`)
   - `CREDENTIAL_SIGNING_LEGACY_KEY` / `CREDENTIAL_SIGNING_KEYS` (optional JSON keyring `{ "k1": "<retired_secret>" }` if legacy verification of valid historical credentials is needed; never set equal to `SECRET_KEY`).
3. Set `ALLOWED_ORIGINS` as a **comma-separated** list of exact trusted frontend HTTPS origins (never `*` or localhost in prod).
4. Set `AUTH_THROTTLE_DB_PATH` outside OS temp dirs and away from `opportunity.db` (defaults cleanly to `backend/.runtime/auth_throttle.db`); keep `TRUST_PROXY_HEADERS=false` unless behind an actual reverse proxy listed explicitly in `TRUSTED_PROXY_IPS`.

---

## 7. `SEC-013` Frontend Rollout & Post-Rollout Verification Plan

### 7.1 Frontend Build & Runtime Rollout Sequence *(Upon Approval)*
1. Promote the `6` frontend files cleanly (`package.json`, `package-lock.json`, `hr/candidates/[id]/page.tsx`, `hr/requests/[id]/page.tsx`; allow `npm run build` to refresh `tsconfig.json`/`next-env.d.ts`).
2. Configure production/local frontend env (`NEXT_PUBLIC_API_URL` matching Main backend origin; in reverse-proxy TLS deployments set `ALLOWED_APP_ORIGINS` / `NEXT_PUBLIC_SITE_URL` to exact public HTTPS frontend origin).
3. Run `npm ci` → `npm audit --json` (`0` vulnerabilities) → `npx tsc --noEmit` → `node --test tests/sec010.test.mjs tests/sec013.test.mjs` → `npx tsx scripts/test-visualizers-dom.ts` → `npm run build` (`38/38` routes + `ƒ Proxy (Middleware)`). *Note: Retain `src/middleware.ts`; Next 16 deprecation notices (`middleware` → `proxy`, React 18 EOL before Next 17) are non-blocking.*
4. Start updated Main backend (`8000`) and Main Next.js production server (`3000`).

### 7.2 Post-Rollout Verification Plan (Execute Immediately After Rollout)
1. **Backend Automated Suite:** Run `pytest tests -v -rs` (expect **`728 passed, 0 failed, 0 skipped`**), plus OSV batch scan (`0` vulnerabilities) and startup health/CORS probes on `8000`.
2. **Frontend Security & HTTP Headers (`3000`):** Verify `CSP`, `X-Frame-Options: DENY`, `X-Content-Type-Options: nosniff`, `Permissions-Policy`, `Referrer-Policy`, `Strict-Transport-Security` (over HTTPS/trusted proxy), `Host`/`X-Forwarded-Host` spoof rejection, loopback redirect parity (`localhost` vs `127.0.0.1`), and `POST`/`DELETE /api/auth/session` `HttpOnly; SameSite=lax` (+ `Secure` under HTTPS) parity.
3. **Browser Smoke Check (`3000`):** Verify login, signup, logout (`401` token revocation check), forced password change, role portals (`student`, `college_admin`, `head_admin`, `hr`, `hr_pending`), 10-domain switcher guards, `/projects`, `/portfolio`, and `/recruitment` with `0` console/page errors — **leaving Pilot (`8001`/`3001`) completely verified untouched**.

---

## 8. `SEC-008` Deployment Blocker Statement

`SEC-008` remains an **explicit deployment blocker for containerized project milestone grading** even after Batch 16 rollout:
- This host lacks any container runtime (`docker`, `podman`, `wsl`, Docker Desktop, Rancher Desktop = unavailable).
- Live Linux container execution (`python:3.11-slim`, `eclipse-temurin:21-jdk-alpine` / `openjdk:21-slim`, `node:20-alpine` with `--network none`, `--cap-drop=ALL`, `--read-only`, `--tmpfs`, `--memory=512m`, `--pids-limit=64`) has **NOT been verified**.
- All `24` templates in [`project_registry.py`](file:///D:/Opportunity/backend/app/services/project_registry.py) (`72` milestones) lack executable test suites (`has_test_files=False`) and continue failing closed (`test_suite_unavailable`) until milestone contracts and deterministic suites are authored and verified on a Docker-enabled host.

---

## 9. Outstanding Human Decisions & Approvals Required

1. **Approve Candidate Promotion:** Confirm promoting the `10` verified candidate files into `D:\Opportunity` and installing `requirements.lock` + `npm ci` + rebuilding Main (`3000`/`8000`).
2. **Approve Live Migration `025`:** Confirm executing cold backup + `alembic stamp 024_practical_projects_and_student_portfolio` + `alembic upgrade 025_auth_token_revocation` on `D:\Opportunity\backend\opportunity.db`.
3. **Decide `SEC-015` Admin Cleanup & `UID=11`:** Confirm deactivating the `22` confirmed test accounts (`cleanup_sec015_admin_sprawl.py --apply`), decide whether `UID=11` (`admin@opportunity.ai`) should be deactivated (`--include-uid 11`) or retained with out-of-band password rotation alongside `UID=5` (`admin@opportunityai.com`).
4. **Decide `SEC-016` Workspace Cleanup:** Confirm deleting untracked accidental files (`opportunity.db` 0 B root, `'`, `backend\2')`, `PID`) and removing Git-tracked `backend\0])`, `backend\15).all()])`, and optionally `frontend\StatusCode`.
5. **Target Production Hosting & `SEC-008` Gate:** Supply isolated production secrets/origins before public launch, and schedule Docker host provisioning + authoring of the `24` project template test suites (plus R-14 Batches B–F curriculum remediation before full academic release).

**Stopped cleanly after preparing this preflight report. Awaiting explicit operator approval before modifying any live files, databases, accounts, or services.**
