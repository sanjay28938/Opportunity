# MAIN — All 10 Domains Diagnostic Activation Report (Live)

**Date:** 2026-12-12
**Project:** `D:\Opportunity` (Main only; Pilot on `:8001`/`:3001` never stopped or modified)
**Authority:** `D:\Opportunity\docs\MAIN_LIVE_SEEDING_MANIFEST.md` (additive-only; executed exactly as written after explicit approval)
**Result:** ✅ All 10 ACTIVE domains now have working live diagnostic assessments, verified in the real browser UI end-to-end.

## 1. What was applied (live)

Pre-seed gate (all read-only): live DB SHA-256 `03320ad239ca39e1f742cbc0187228eb81cd3046fcdcac88d3862b6be098cc14` matched the documented baseline; `integrity_check = ok`; FK violations = only the 6 pre-existing `task_hints` orphans; row counts matched the manifest “Before” exactly. Only the Main backend listener on `:8000` was stopped. A consistent backup was created via the SQLite backup API and verified before any write:

- Backup: `backend/.runtime/opportunity_pre_domain_seed_20261212-225045.db` (90 MB)
- Backup SHA-256: `95d2da6a7fbf6770e62f478c53076139e4de5422b0b0e7b14b270947997c17be`
- Backup integrity `ok`; all 15 baseline table counts matched the live DB.

Seeds applied (Main backend stopped):

```powershell
cd D:\Opportunity\backend
venv\Scripts\python.exe scripts\seed_domain_diagnostics.py --live
# domain 5: seeded test_set_id=5,  questions=30, skills_created=5,  composition_valid=True
# domain 6: seeded test_set_id=6,  questions=30, skills_created=7,  composition_valid=True
# domain 7: seeded test_set_id=7,  questions=30, skills_created=7,  composition_valid=True
# domain 8: seeded test_set_id=8,  questions=30, skills_created=7,  composition_valid=True
# domain 9: seeded test_set_id=9,  questions=30, skills_created=7,  composition_valid=True
# domain 10: seeded test_set_id=10, questions=30, skills_created=12, composition_valid=True

venv\Scripts\python.exe -c "from app.database import SessionLocal; from app.curriculum.seed_roadmap_topics import seed_roadmap_topics; db=SessionLocal(); print(seed_roadmap_topics(db, keys=['data_engineer'])); db.close()"
# {'domains': 1, 'weeks_created': 0, 'days_created': 0, 'concepts_created': 182, 'concepts_skipped': 0}
```

Both seeders are INSERT-only with existence guards (idempotent; re-runs skip). **No existing student, profile, plan, progress, or domains 1–4 diagnostic record was modified or deleted.** Domains 1–4 test sets (IDs 1–4, names/status/version) verified byte-identical after seeding.

## 2. Post-seed DB verification (read-only)

| Table | Expected | Actual |
|---|---:|---:|
| `skills` | 81 | 81 ✅ |
| `questions` | 300 | 300 ✅ |
| `test_sets` | 10 | 10 ✅ |
| `test_set_questions` | 300 | 300 ✅ |
| `concepts` | 8,482 | 8,482 ✅ |
| `users` / `profiles` / `plans` / `plan_steps` (seed delta) | unchanged (114 / 53 / 24 / 494) | unchanged by seeds ✅ |
| `curriculum_weeks` / `curriculum_days` / `day_tasks` / `quick_check_questions` | unchanged | unchanged ✅ |

- `PRAGMA integrity_check` → `ok`.
- `PRAGMA foreign_key_check` → exactly the 6 documented pre-existing `task_hints` orphans (present before seeding, untouched).
- One active test set and 30 approved questions per domain for **all 10 domains**; domain 9 has 182 published `roadmap_data_engineer_%` concepts chained to its existing weeks/days.
- Post-seed DB SHA-256 immediately after seeding: `a495898b664f5a2eb879c44d4b4476161575e8195a70a9146314c974abc462a3` (superseded by later legitimate app writes, incl. the 10 verification accounts in §4).

## 3. Regression, security, build

- Focused backend suites (domain-alignment repair, plans, mock mode, phase 2a/2b/3a/3b/4, profiles, roadmap curriculum/spec, curriculum engine, diagnostic): **134 passed**.
- Frontend `npx tsc --noEmit`: exit 0. Production build (`npm run build`): success; Main frontend restarted on the new build (`:3000` → HTTP 200).
- Main backend restarted on repaired code: `GET /health` ok; `GET /domains/registry/all` → 10/10 `ACTIVE` + enrollable.
- Ownership / tenant isolation / duplicate-submission / retry behaviour are covered by the phase-3 diagnostic + integrity suites in the 134-test run; live browser evidence (§4) confirms each student only ever sees and submits their own domain's assessment (exactly one completed attempt per verification user, 30 persisted answers each, attempt→test-set mapping 1:1 with the chosen domain — no cross-domain leakage, no duplicates).

## 4. Live browser verification — 10-domain diagnostic table

Real Chromium UI flow per domain (fresh `browser_verify_dN@example.com` student, BCA Semester 3): signup → 5-step onboarding with domain selection → academic configuration → “Start 30-Q Benchmark” → 30 domain-specific questions answered in the UI → submit → server-side scoring on the result page → refresh persistence → “Start Today's Lesson” → `/my-learning` with the correct domain plan. Full detail: `MAIN_ALL_10_DOMAINS_BROWSER_VERIFICATION.md` §6 and `MAIN_DIAGNOSTIC_ASSESSMENT_AUDIT.md` §6.

| # | Domain | Attempt | Score | Calibrated level | Plan verified in UI |
|---|---|---:|---|---|---|
| 1 | Java Developer | #24 | 5/30 (17%) | Beginner Track | ✅ Java Developer · Week 1 of 26 |
| 2 | Python Developer | #25 | 10/30 (33%) | Beginner Track | ✅ Python Developer · Week 1 of 26 |
| 3 | Full Stack Web Developer | #26 | 6/30 (20%) | Beginner Track | ✅ Full Stack Web Developer · Week 1 of 26 |
| 4 | Data Analyst | #27 | 12/30 (40%) | Beginner Track | ✅ Data Analyst · Week 1 of 26 |
| 5 | Forward Deployed Engineer | #18 | 3/30 (10%) | Beginner Track | ✅ Forward Deployed Engineer · Week 1 of 26 |
| 6 | Backend Developer | #19 | 12/30 (40%) | Beginner Track | ✅ Backend Developer · Week 1 of 26 |
| 7 | Data Scientist | #20 | 9/30 (30%) | Beginner Track | ✅ Data Scientist · Week 1 of 26 |
| 8 | AI / Machine Learning Engineer | #21 | 4/30 (13%) | Beginner Track | ✅ AI / Machine Learning Engineer · Week 1 of 26 |
| 9 | Data Engineer | #22 | 7/30 (23%) | Beginner Track | ✅ Data Engineer · Week 1 of 26 + Day-1 seeded concept opened |
| 10 | UI/UX Designer | #23 | 6/30 (20%) | Beginner Track | ✅ UI/UX Designer · Week 1 of 26 |

Every domain's Question 1 was its own subject matter (e.g. FDE log telemetry, Backend SQL indexing, AI/ML attention scaling, UI/UX design tokens) — no domain displayed another domain's questions. Browser answers used the first listed option throughout (near-chance scores), so all ten calibrated to Beginner; the higher calibrated levels (beginner_plus → Week 5, intermediate → Week 10, advanced → Week 18) and server-side grading extremes (all-correct → advanced 30/30, all-wrong → beginner 0/30) were verified on the isolated clone (`verify_domain_readiness_clone.py` 47/47; `verify_all_domains_clone.py` 10/10 with rotated target levels). The authoritative scoring rules have no separate “Master” track — Advanced is the maximum calibrated level. No scores or mastery are fabricated: results are computed server-side from submitted answers and persisted as `test_answers`/`diagnostic_tests` rows.

Verification artifacts left in the live DB (disclosed): 10 `browser_verify_*` users + profiles, attempts #18–#27, 300 test answers. Pre-existing data otherwise untouched (`plans` 24, `plan_steps` 494 unchanged; contaminated legacy plan 24 was **not** overwritten, per policy — its owner regenerates via the UI under the repaired code).

## 5. Rollback status

Rollback was **not required** — every post-seed check matched expectations exactly. The verified pre-seed backup is retained at `backend/.runtime/opportunity_pre_domain_seed_20261212-225045.db` (SHA-256 above); restore procedure and surgical rollback SQL are documented in `MAIN_LIVE_SEEDING_MANIFEST.md` §5 should they ever be needed.

## 6. Final state

- Main backend `:8000` healthy (repaired code), Main frontend `:3000` healthy (fresh production build); Pilot `:8001`/`:3001` healthy and untouched throughout.
- `backend/.runtime/auth_throttle.db` preserved (backend live; not deleted).
- Git: branch `integration/phase1-phase2-mastery`; **all changes left uncommitted** (no commit/push/reset/clean performed).
- Reports updated: `MAIN_DIAGNOSTIC_ASSESSMENT_AUDIT.md`, `MAIN_ALL_10_DOMAINS_BROWSER_VERIFICATION.md`, this report.

## 7. Acceptance criteria

- [x] All 10 domains have working live diagnostic assessments (1 active set, 30 approved domain-specific questions, correct skill/domain chains, required composition, shuffled options handled server-side).
- [x] Students can start, complete and submit their domain-specific diagnostic in the browser for all 10 domains.
- [x] Results are evaluated server-side and persisted correctly (verified after refresh; DB attempt/answer rows match).
- [x] Generated learning plan uses the correct domain for all 10 domains (UI header + domain-specific curriculum; Data Engineer seeded concepts render in lessons).
- [x] Domains 1–4 unchanged and still working; no existing student/curriculum/progress records overwritten.
- [x] Exact expected totals (81 / 300 / 10 / 300 / 8,482), integrity ok, only the 6 pre-existing FK orphans.

**Complete — verified by actual live browser workflows for all 10 domains, not row counts alone.**
