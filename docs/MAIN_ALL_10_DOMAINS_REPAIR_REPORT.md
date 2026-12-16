# MAIN — All 10 Domains Repair Report

**Date:** 2026-12-12  
**Workspace:** `D:\Opportunity` (Main only; Pilot untouched)  
**DB policy:** live `opportunity.db` **not mutated** — all verification on an isolated clone (`.runtime/audit_clone.db`). Live SHA-256 before and after: `03320ad239ca39e1f742cbc0187228eb81cd3046fcdcac88d3862b6be098cc14`. All work left **uncommitted** on branch `integration/phase1-phase2-mastery`. No paid APIs used (mock/template generation only).

## 1. Defects repaired

| # | Defect | Fix |
|---|---|---|
| 1 | AI/ML and domains 5–10 plans generated from the Full Stack template (`is_web = not(java\|data\|python)`) | Canonical order-sensitive `resolve_domain_key()`; authored template outlines/projects for FDE, Backend, Data Scientist, AI/ML, Data Engineer, UI/UX; assembly-primary precedence when published weeks exist; unknown roles get role-named generic plans, never web |
| 2 | Plan domain resolution fragile (diagnostics/skills could mismatch) | `_resolve_plan_domain_id()`: profile.domain_id → registry name/slug → DB name; resolved ID drives diagnostic lookup, core skills and assembly |
| 3 | No diagnostics for domains 5–10 | 180 hand-authored, composition-validated questions (`diagnostic_questions.py`) + idempotent live-guarded seed script |
| 4 | Data Engineer had 0 published concepts | Authored 182-day / 10-stage roadmap spec via reproducible builder (`build_data_engineer_roadmap.py`); roadmap JSON now 11 keys; clone seed created 182 concepts |
| 5 | Assembly checkpoints counted weeks (≈26) with duplicated/generic topics | Duration-based 20-day cadence, covering-week phase names, cumulative deduplicated target concepts |
| 6 | “Mark done” bypassed mastery (bare toggle → done) | Server-side evidence gate in `toggle_plan_step` (409 without evidence): learn steps need completed published concepts (+ passing quick check where present) or the day's `StudentDayProgress`; practice/project steps need a submitted task attempt; unmarking never gated; unresolvable legacy steps refused with 409. Frontend already surfaces toggle errors — no UI change needed |

## 2. Key files

- `backend/app/ai/template_generator.py` — `resolve_domain_key`, `DOMAIN_PHASE_OUTLINES`, `DOMAIN_PROJECT_OUTLINES`, registry-competency skill gaps.
- `backend/app/services/plan_service.py` — `_resolve_plan_domain_id`, assembly-primary `generate_and_save_plan` (`source="curriculum"`), `_step_completion_evidence` + 409 gate.
- `backend/app/services/curriculum_assembly_service.py` — `_build_week_checkpoint_schedule` (duration cadence, cumulative deduped topics).
- `backend/app/curriculum/diagnostic_questions.py` *(new)* — 180 questions, domains 5–10.
- `backend/app/curriculum/data/roadmap_curriculum.json` — `data_engineer` spec added (182 days).
- `backend/scripts/build_data_engineer_roadmap.py` *(new)* — reproducible spec builder.
- `backend/scripts/seed_domain_diagnostics.py` *(new)* — idempotent, composition-validating, live-guarded seed.
- `backend/scripts/verify_all_domains_clone.py` *(new)* — 10-domain clone E2E.
- `backend/tests/test_domain_alignment_repair.py` *(new)* — classification/contamination, diagnostic bank, DE spec, checkpoint cadence, toggle gate.
- `backend/tests/test_plans.py`, `test_mock_mode.py` — updated to the gated contract (409 without evidence; success paths covered by new tests and the live-sync test completing the lesson first).
- `backend/tests/test_roadmap_curriculum.py` — spec key count 10 → 11, concept IDs 1820 → 2002.

Earlier-phase fixes retained: all 10 domains `ACTIVE`/enrollable in the registry, unified `/my-learning`, `/profile` onboarding-probe and skill-length fixes.

## 3. Verification

**Focused test suites:** `134 passed` — `test_domain_alignment_repair`, `test_plans`, `test_mock_mode`, `test_phase4_roadmap`, `test_curriculum_engine_phase1`, `test_profiles`, `test_roadmap_curriculum`, `test_phase2a_curriculum`, `test_phase2b_batch2_repairs`, `test_phase2b_tasks`, `test_phase3_diagnostic`, `test_phase3a_integrity`, `test_phase3b_beginner_experience`.

**Known environmental failure (pre-existing, unrelated):** `test_security_batch9a_sec014a.py::test_live_throttle_db_not_created_by_tests` fails because `.runtime/auth_throttle.db` legitimately exists while the backend is live. Per constraints it was **not** deleted. Suite result otherwise: 19 passed, 1 failed.

**Clone E2E (isolated DB, after diagnostic + DE seeds):** 10/10 domains passed enroll → diagnostic (target starting level hit) → plan (`source=curriculum`, first phase = expected DB week) → lesson completion → gate 409-before / 200-after → persisted done-state. Details in `MAIN_ALL_10_DOMAINS_BROWSER_VERIFICATION.md`.

**Runtime:** Main backend restarted on the repaired code (`127.0.0.1:8000`); `GET /health` → `{"status":"ok"}`; `GET /domains/registry/all` → 10 domains, all `ACTIVE` + enrollable; frontend `:3000` responding; Pilot (`:8001`/`:3001`) untouched.

## 4. Progress preservation

No existing plans, steps, attempts or progress rows were overwritten or deleted. Contaminated plan 24 remains as-is until its owner regenerates (UI regenerates plan content; completed-step sync derives day progress from step order only after the gate passes). Student IDs and stable IDs unchanged.

## 5. Pending live seeding (explicit approval required)

Run against the live DB when approved (clone-verified commands):

```powershell
cd D:\Opportunity\backend
venv\Scripts\python.exe scripts\seed_domain_diagnostics.py --live
venv\Scripts\python.exe -c "from app.database import SessionLocal; from app.curriculum.seed_roadmap_topics import seed_roadmap_topics; db=SessionLocal(); print(seed_roadmap_topics(db, keys=['data_engineer'])); db.close()"
```

Expected: diagnostics — six domains seeded/skipped with 30 composition-valid questions each; roadmap — `concepts_created=182` (or skipped if present). Then restart the Main backend and spot-check one domain-5…10 enrollment.

## 6. Companion reports

- `MAIN_DOMAIN_CURRICULUM_MAPPING_AUDIT.md`
- `MAIN_DIAGNOSTIC_ASSESSMENT_AUDIT.md`
- `MAIN_CHECKPOINT_DOMAIN_ALIGNMENT_AUDIT.md`
- `MAIN_ALL_10_DOMAINS_BROWSER_VERIFICATION.md`
