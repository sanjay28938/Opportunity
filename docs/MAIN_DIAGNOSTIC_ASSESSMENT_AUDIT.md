# MAIN — Diagnostic Assessment Audit (Domains 5–10 Repair)

**Date:** 2026-12-12  
**Scope:** `D:\Opportunity` (Main only)  
**Method:** live-DB read-only inventory, authoring of a validated question bank, clone-only seeding and full diagnostic runs. Live DB untouched this phase.

## 1. Before / after

| Domain | Live before (read-only) | Clone after seed |
|---|---|---|
| 1 Java Developer | 1 active set, 30 approved questions | unchanged |
| 2 Python Developer | 1 active set, 30 approved questions | unchanged |
| 3 Full Stack Web Developer | 1 active set, 30 approved questions | unchanged |
| 4 Data Analyst | 1 active set, 30 approved questions | unchanged |
| 5 Forward Deployed Engineer | **none** | 1 active set, 30 approved, composition-valid |
| 6 Backend Developer | **none** | 1 active set, 30 approved, composition-valid |
| 7 Data Scientist | **none** | 1 active set, 30 approved, composition-valid |
| 8 AI / Machine Learning Engineer | **none** | 1 active set, 30 approved, composition-valid |
| 9 Data Engineer | **none** | 1 active set, 30 approved, composition-valid |
| 10 UI/UX Designer | **none** | 1 active set, 30 approved, composition-valid |

Missing diagnostics for domains 5–10 were a real enrollment blocker: `start_or_resume_test` requires onboarding + an assigned domain, so those students had no domain-specific placement path and fell back to generic/complete-beginner handling.

## 2. Required composition (unchanged contract)

`diagnostic_service.REQUIRED_COMPOSITION` per difficulty (10 questions each, 30/domain):

| Difficulty | concept_mcq | output_prediction | spot_the_error | complete_the_code |
|---|---:|---:|---:|---:|
| basic | 4 | 3 | 2 | 1 |
| intermediate | 3 | 3 | 2 | 2 |
| advanced | 3 | 4 | 1 | 2 |

## 3. Authored bank

`backend/app/curriculum/diagnostic_questions.py` contains **180 hand-authored questions** (30 × domains 5–10). Each entry carries difficulty, pattern, a registry-competency skill index, question text, 4 distinct options, the exact correct option string, and an explanation. Content is domain-specific (e.g. FDE deployment/SSO/idempotency, Backend N+1/cache stampede/sagas, Data Science leakage/CI drift, AI/ML attention/LoRA/quantization, Data Engineering watermarks/SCD/Delta, UI/UX WCAG/tokens/usability). No renamed placeholders from other domains.

Machine checks (script + `test_diagnostic_question_bank_composition_domains_5_to_10`):

- per-domain counts exactly match the grid above;
- `correct_answer` is always one of the 4 options;
- options are 4 and distinct; question texts are unique per domain.

## 4. Seeding (clone-verified, idempotent, live-guarded)

`backend/scripts/seed_domain_diagnostics.py`:

- ensures exact-name `Skill` rows for registry competencies (created on clone: D5 ×5, D6 ×7, D7 ×7, D8 ×7, D9 ×7, D10 ×12) — pre-existing garbage comma-split skill rows for domain 5 are left untouched;
- inserts the 30 questions as `status="approved"` with a reviewer note;
- creates one `active` TestSet with ordered `TestSetQuestion` positions and runs `validate_test_set_composition` before commit (rollback on failure);
- skips a domain that already has an active set;
- **refuses to run against `opportunity.db` unless `--live` is passed**.

Clone run output (all six): `status=seeded`, `questions=30`, `composition_valid=True`.

## 5. End-to-end diagnostic evidence (clone)

The clone E2E script (`verify_all_domains_clone.py`) completed a real 30-question diagnostic per domain with deterministic correct/wrong patterns targeting each starting level. Result: `diagnostic_starting_level` matched the target for all 10 domains (advanced ×3, beginner ×3, beginner_plus ×2, intermediate ×2 in rotation), and plan generation started at the expected curriculum week (1 / 5 / 10 / 18). Scores are computed server-side from submitted answers against `correct_answer`; no fabricated scores are persisted by the seed (seeding creates questions only, never attempts/results).

## 6. Live activation (applied 2026-12-12, per `MAIN_LIVE_SEEDING_MANIFEST.md`)

Applied with explicit approval after: live hash verified unchanged (`03320ad239ca39e1f742cbc0187228eb81cd3046fcdcac88d3862b6be098cc14`), integrity `ok`, counts matched baseline; **only Main backend `:8000` stopped** (Pilot `:8001`/`:3001` untouched and healthy throughout); consistent backup taken via SQLite backup API and verified (`.runtime/opportunity_pre_domain_seed_20261212-225045.db`, SHA-256 `95d2da6a7fbf6770e62f478c53076139e4de5422b0b0e7b14b270947997c17be`, integrity `ok`, all 15 baseline counts matched).

Commands run (Main backend stopped):

```powershell
cd D:\Opportunity\backend
venv\Scripts\python.exe scripts\seed_domain_diagnostics.py --live
# → domain 5: seeded, test_set_id=5, questions=30, skills_created=5, composition_valid=True
# → domain 6: seeded, test_set_id=6, questions=30, skills_created=7, composition_valid=True
# → domain 7: seeded, test_set_id=7, questions=30, skills_created=7, composition_valid=True
# → domain 8: seeded, test_set_id=8, questions=30, skills_created=7, composition_valid=True
# → domain 9: seeded, test_set_id=9, questions=30, skills_created=7, composition_valid=True
# → domain 10: seeded, test_set_id=10, questions=30, skills_created=12, composition_valid=True

venv\Scripts\python.exe -c "from app.database import SessionLocal; from app.curriculum.seed_roadmap_topics import seed_roadmap_topics; db=SessionLocal(); print(seed_roadmap_topics(db, keys=['data_engineer'])); db.close()"
# → {'domains': 1, 'weeks_created': 0, 'days_created': 0, 'concepts_created': 182, 'concepts_skipped': 0}
```

Post-seed verification (read-only): integrity `ok`; foreign-key violations = exactly the 6 pre-existing `task_hints` orphans (untouched); totals reached exactly — `skills` 81, `questions` 300, `test_sets` 10, `test_set_questions` 300, `concepts` 8,482; `users`/`profiles`/`plans`/`plan_steps`/`day_tasks`/`quick_check_questions` unchanged by the seeds (delta 0); domains 1–4 test sets (IDs 1–4) byte-identical in name/status/version. Main backend then restarted (`/health` ok, registry 10/10 ACTIVE + enrollable). Rollback was **not** required; the verified pre-seed backup is retained.

### Live browser verification (real UI, 10/10 domains)

One fresh student per domain (`browser_verify_dN@example.com`) completed the full UI flow: signup → 5-step onboarding (domain selected) → “Start 30-Q Benchmark” → answered all 30 questions in the UI → server-scored result page → refresh (result persisted) → “Start Today's Lesson” → `/my-learning` header showing the **correct domain, Week 1 of 26**. Every Question 1 shown was domain-specific (no cross-domain leakage), e.g. Java polymorphism output, Python generator exhaustion, Full Stack HttpOnly/XSS, Data Analyst median-vs-outliers, FDE post-release log telemetry, Backend unindexed `SELECT` plan, Data Scientist median imputation, AI/ML scaled dot-product attention, Data Engineer data-quality purpose, UI/UX design tokens.

| Domain | Attempt | Score | Calibrated level | Correct-domain plan |
|---|---:|---|---|---|
| 1 Java Developer | #24 | 5/30 (17%) | Beginner Track | ✅ Week 1 of 26 |
| 2 Python Developer | #25 | 10/30 (33%) | Beginner Track | ✅ Week 1 of 26 |
| 3 Full Stack Web Developer | #26 | 6/30 (20%) | Beginner Track | ✅ Week 1 of 26 |
| 4 Data Analyst | #27 | 12/30 (40%) | Beginner Track | ✅ Week 1 of 26 |
| 5 Forward Deployed Engineer | #18 | 3/30 (10%) | Beginner Track | ✅ Week 1 of 26 |
| 6 Backend Developer | #19 | 12/30 (40%) | Beginner Track | ✅ Week 1 of 26 |
| 7 Data Scientist | #20 | 9/30 (30%) | Beginner Track | ✅ Week 1 of 26 |
| 8 AI / Machine Learning Engineer | #21 | 4/30 (13%) | Beginner Track | ✅ Week 1 of 26 |
| 9 Data Engineer | #22 | 7/30 (23%) | Beginner Track | ✅ Week 1 + Day-1 lesson opened (seeded concept rendered) |
| 10 UI/UX Designer | #23 | 6/30 (20%) | Beginner Track | ✅ Week 1 of 26 |

Notes: browser runs answered via the first listed option on every question (near-chance scores), so all calibrated to Beginner; the authoritative level→start-week mapping for higher scores (beginner_plus→Week 5, intermediate→Week 10, advanced→Week 18; no separate “Master” track exists in the scoring rules) was verified on the clone (§5) and by the grading-extremes check (all-correct → advanced, 30/30 `is_correct`; all-wrong → beginner, 0/30) in `verify_domain_readiness_clone.py`. DB confirms exactly one completed attempt per verification user mapped to that domain's test set (300 `test_answers` total) — no duplicates, no cross-domain attempts. Domains 1–4 continue to work unchanged live.
