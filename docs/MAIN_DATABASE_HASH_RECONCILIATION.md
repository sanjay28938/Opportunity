# OpportunityAI Main — Database Hash Reconciliation Report (2026-12-13)

**Scope:** Strictly read-only (`sqlite3 ...?mode=ro`) verification of `D:\Opportunity\backend\opportunity.db` against `D:\Opportunity\backend\backups\security-remediation-2026-12-13\main_pre_remediation.db` and `D:\Opportunity\backend\backups\security-remediation-master-2026-12-13\opportunity_pre_master.db`. Zero database writes were performed.

---

## 1. File-Level Hash & SQLite Header Comparison

| Artifact | Size (bytes) | SHA-256 | `integrity_check` | `page_count` | `freelist_count` | `schema_version` | `alembic_version` | FK Violations |
|---|---:|---|---|---:|---:|---:|---|---:|
| Earlier Audit Baseline (recorded post-R9, pre-remediation) | 100,311,040 | `762dbbf7d68c1b547932617aca9f92434d9ea195497672d48d7bb7f02a0e2747` | `ok` (recorded) | — | — | — | `026_agent_system` | 6 |
| `main_pre_remediation.db` (Batch A backup, `11:34 IST`) | 100,311,040 | `ceaac25d235c122a8997d24ad4fe079df15f2c83bec7dcc8205b45fe89896dcc` | `('ok',)` | 24,490 | 0 | 1 | `026_agent_system` | 6 |
| `opportunity_pre_master.db` (Master backup, `13:06 IST`) | 100,311,040 | `ceaac25d235c122a8997d24ad4fe079df15f2c83bec7dcc8205b45fe89896dcc` | `('ok',)` | 24,490 | 0 | 1 | `026_agent_system` | 6 |
| **Current Live `opportunity.db`** (`mtime 14:04:40 IST`) | **100,335,616** | **`a1d688c4d21b99ae5b4f758bbbaee7fefdfc61c7c5f59bda12567f60db4ef1f9`** | **`('ok',)`** | **24,496** | **1** | **425** | **`026_agent_system`** | **6** |

### Why `762dbbf7...` vs `ceaac25d...` Differed at Identical `100,311,040` B Size
1. Both `main_pre_remediation.db` and `opportunity_pre_master.db` were created using SQLite's online backup API (`sqlite3.Connection.backup()`), which produces a clean physical serialization with `PRAGMA schema_version = 1` and `freelist_count = 0`, whereas the live `opportunity.db` retained `PRAGMA schema_version = 425`.
2. Crucially, `main_pre_remediation.db` (`11:34 IST`) and `opportunity_pre_master.db` (`13:06 IST`) have the **exact same SHA-256 (`ceaac25d...`)**, proving zero logical or physical divergence in live `opportunity.db` across Batches A–D and the Master pre-baseline.

---

## 2. Full 95-Table Row-by-Row Diff (`PRE_MASTER` vs Current `LIVE`)

A full sorted-row SHA-256 digest was computed across all **95 tables** (`36,495` total live rows):
- **Schema diff:** `only_in_live = {}`, `only_in_pre_master = {}` (zero DDL/migration changes).
- **Table content diff:** **93 of 95 tables are 100% row-identical** (identical row counts and sorted-row SHA-256 digests).
- **Only 2 tables changed:**

| Table | `PRE_MASTER` Rows | `LIVE` Rows | Delta | Exact Diff |
|---|---:|---:|---:|---|
| `diagnostic_tests` | 27 | 29 | **+2** | Added rows `id=28` (`started_at=2026-12-13 08:33:37.336581 UTC`, `completed_at=08:34:40.026837 UTC`, `is_completed=1`, `score=6/30`, `20.0%`, `starting_level='beginner'`) and `id=29` (`started_at=08:33:37.340619 UTC`, `completed_at=None`, `is_completed=0`, duplicate start `4ms` after `id=28`). Both belong to `user_id=114`, `domain_id=8`, `test_set_id=8`. |
| `test_answers` | 453 | 483 | **+30** | Added rows `id=454..483` (`test_id=28`, created `2026-12-13 08:33:47.062047` – `08:34:40.013554 UTC`). |

### Exact Attribution & Timestamp Verification
- **Actor:** Existing student account `user_id=114` (`trisha@gmail.com`, `role='student'`, `college_id=2`, created `2026-12-12 07:44:50 UTC`).
- **Time:** `2026-12-13 08:33:37` – `08:34:40 UTC` = **`2026-12-13 14:03:37` – `14:04:40 IST`**.
- **Filesystem `mtime` match:** `opportunity.db` `LastWriteTime` is **`2026-12-13 14:04:40.050917 IST` (`08:34:40.050917 UTC`)** — matching the exact completion timestamp of `diagnostic_tests.id=28` and `test_answers.id=483`.
- **Conclusion:** The hash progression `762dbbf7...` -> `a1d688c4...` (`+24,576` B / `+6` SQLite pages) is **completely explained by legitimate interactive browser diagnostic usage on `:8000`/`:3000` at 14:03–14:04 IST** (immediately preceding the 14:05 IST user screenshots), **not** test pollution or unauthorized tampering. All student accounts (`users=124`), curriculum rows (`concepts=8,482`, `quick_check_questions=12,836`, `day_tasks=1,823`, `task_hints=5,307`), plans (`24`), and progress tables remain completely intact.

---

## 3. Critical Table Counts (Current Live `opportunity.db`)

| Table | Live Rows | Table | Live Rows |
|---|---:|---|---:|
| `users` | 124 | `quick_check_questions` | 12,836 |
| `colleges` | 45 | `day_tasks` | 1,823 |
| `companies` | 20 | `task_hints` | 5,307 |
| `domains` | 11 | `student_concept_progress` | 5 |
| `curriculum_weeks` | 286 | `student_day_progress` | 13 |
| `curriculum_days` | 2,002 | `student_task_attempts` | 3 |
| `concepts` | 8,482 | `plans` / `plan_steps` | 24 / 494 |
| `audit_logs` | 149 | `project_credentials` | 18 |
| `user_token_states` | 22 | `revoked_tokens` | 12 |
| `understanding_attempt_history` | 10 | `daily_activities` / `student_reflections` | 4 / 0 |
