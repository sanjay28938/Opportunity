# R4 Completion Report — Parquet URL fix (2026-12-12/13)

**Scope executed (exact, nothing more):** replace `https://parquet.apache.org/documentation/` → `https://parquet.apache.org/docs/` in concept `content_blocks`. The 6 orphan `task_hints` were **left unchanged** per instruction (separate impact assessment pending).

## Changed records (live)
- **20 concepts updated** (all domain 9, `published`, roadmap set): `roadmap_data_engineer_w3d7`, `w4d1–w4d7`, `w5d1–w5d7`, `w6d1–w6d5`.
- No other table/row changed. Counts before=after: users 124, profiles 63, plans 24, plan_steps 494, concepts 8,482, questions 300, test_sets 10, test_set_questions 300, test_answers 453, day_tasks 1,823, task_hints 1,569, quick_check_questions 8,842, student_day_progress 13.
- Content-hash audit vs pre-write snapshot: exactly the 20 target rows changed; all other 8,462 `content_blocks` byte-identical.

## Clone-first evidence
- Isolated clone `.runtime/r4_clone.db` (SQLite backup of live): 20/20 rows updated, integrity `ok`, FK = 6 `task_hints` (unchanged), 0 remaining old URL, 20 with new URL.
- Clone server (`:8010`, copy DB, mock mode): fresh signup+login OK; `GET /curriculum/days/4/1`, `3/7`, `6/5` (`domain_id=9`) all 200, new URL present, old URL absent (3/3 sampled days).

## Live execution
- Baseline verified pre-write: SHA-256 `26e97bf9…683dd01` (exact match or abort). Main `:8000` stopped (Pilot untouched).
- **Fresh verified backup before write:** `.runtime/opportunity_pre_r4_20261212-234605.db`, SHA-256 `ad39dd1fd882581f15053c662f10859c1353b8c587b222cc0e12e182e8e96f07`, integrity `ok`, contains all 20 pre-fix rows (rollback = restore this file per manifest procedure).
- Applied single `UPDATE … REPLACE` (rowcount 20). Post-write: integrity `ok`; FK still exactly 6 `task_hints` orphans (untouched); 0 old URL / 20 new URL; target contents byte-match the verified clone; **post live SHA-256 `905bd1d8587798993967b0d50b007b2111d113b6a312cda3079aa076254bf57c`**.
- Main restarted detached (mock mode warning present, unsafe-host execution off), `/health` ok; Pilot `:8001` ok throughout.

## Tests & browser
- Regression: `tests/test_domain_alignment_repair.py + test_hints.py + test_code_trace_and_authentic_curriculum.py + test_curriculum_engine_phase1.py` — **34 passed** (in-memory suite; + earlier 14 passed for alignment+hints subset).
- Live API: existing D9 verification user login 200; days 4/1, 3/7, 6/5 return new URL, no old URL (3/3).
- Browser (`:3000`, existing `browser_verify_d9` user, no new live records): D9 W4D1 lesson opens in UI (`/curriculum/day/4/1` → my-learning day view), concept modal renders (Deep Dive/teaching modes visible; screenshot `.runtime/r4_screenshots/d9_w4d1_lesson_modal.jpeg`). Note: source links are markdown inside theory paragraphs — API is the authoritative carrier; modal shows link text, not raw URLs (pre-existing rendering behaviour, unchanged by R4).
- Student progress preservation: plans/test_answers/progress counts identical pre/post; no re-seeding performed.

## Registry
- `RESOURCE_REGISTRY.csv` row `RES-D9-006` updated: URL corrected to `https://parquet.apache.org/docs/`, status FIXED 2026-12-12 (R4).

## Remaining issues (unchanged by R4)
6 orphan `task_hints` (awaiting separate impact assessment) · R1 publication (clone-validated, see `R1_RECONCILIATION_REPORT.md`) · R2 Quick Checks · R3 hints · R5 milestone exams · R6–R9.

## Next approval gate
**R1 live publish (Tier A, 5,018 status transitions)** — clone-validated; requires explicit go before any live write. Holds (D2 legacy 24, D3 reviewed 1) and archived 257 remain untouched unless separately approved.
