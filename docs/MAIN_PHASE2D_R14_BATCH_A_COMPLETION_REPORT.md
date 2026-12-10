# OpportunityAI Main — Phase 2D (`R-14`) Batch A Completion Report
## Critical Student Curriculum Safety Repairs (`A1`, `A2`, `A3`)

**Workspace:** `D:\Opportunity`  
**Branch & HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (preserved; no commits, resets, cleans, merges, or pushes)  
**Scope Executed:** R-14 Batch A ONLY (Batches B–F deferred for future approval)  
**Pilot Isolation:** `D:\Opportunity-Pilot` and Pilot services (`127.0.0.1:8001`, `localhost:3001`) untouched.  

---

## 1. Executive Summary

All three critical student-facing safety defects identified in the [R-14 Curriculum Academic Audit](file:///D:/Opportunity/docs/MAIN_PHASE2D_R14_CURRICULUM_ACADEMIC_AUDIT_REPORT.md) and scoped to **Batch A** have been repaired and verified across automated unit/integration tests, TypeScript/Next.js production builds, and an isolated clone browser rehearsal:

1. **A1 — Draft Curriculum Leakage Enforced:** Student-facing curriculum, roadmap assembly, task, reflection, quick-check, and understanding routes now enforce consistent publication gating (`CurriculumWeek.status == "published"` AND `CurriculumDay.status == "published"`, plus `Concept.status == "published"` and active/enrollable domain boundaries). Direct ID requests against draft/archived/authoring-only records return `404`/`400`, while Week 1–2 published student learning and `head_admin` syllabus authoring remain intact.
2. **A2 — Zero-Quick-Check Concept Deadlock Fixed:** Concepts with `quick_checks.length === 0` (`84` Week 2 concepts plus partial Week 1 concepts across Domains 1–4) no longer evaluate `0 >= 0` as `"Concept Drill Completed"`. `ConceptReader` now displays an explicit `"No Quick Checks Configured Yet"` Lesson Review state with a `"Mark Concept Reviewed & Continue"` action that records completion progress cleanly without fabricating quiz passes, CUI evidence, or spaced review items, unblocking Practice Tasks immediately.
3. **A3 — Spreadsheet / Excel Task Handling Secured:** `spreadsheet_analysis` tasks (`D4 W1D2` `task_d4_w1d2` and `D4 W1D3` `task_d4_w1d3`) now resolve to `"spreadsheet"` instead of falling back to `"python"`. Both backend sandbox/grader execution paths (`/run` and `/grade`) explicitly return `status="unsupported"` without invoking Python/Node/SQL execution or emitting false CUI evidence, while `TaskCard` and `TopicPillarsModal` render a clean non-executable guided formula workflow (`"Save Formula Draft & Compare Reference"`).

---

## 2. Modified & Added Files

| Area | File | Summary of Change |
|---|---|---|
| **A1 / A3 Backend Service** | [`curriculum_service.py`](file:///D:/Opportunity/backend/app/services/curriculum_service.py) | Added `_is_domain_student_accessible`, `is_week_published_for_student`, `is_day_published_for_student`, `is_concept_published_for_student`, `get_published_concept_for_student`, `get_published_day_for_student`, `get_published_task_for_student`; wired publication checks into `/weeks`, `/days`, `prev_day` lookup, `/concepts/{id}/complete`, `/quick-checks/{id}/answer` (validated before SQLite `BEGIN IMMEDIATE`), task hint/attempt/run/grade, reflection, pilot feedback, `sync_plan_steps_to_curriculum`, and `get_todays_drill_summary`. Added `resolve_task_runtime_language` `"spreadsheet"` handling and `_is_spreadsheet_task_or_language` guards in `run_task_code_in_sandbox` & `grade_task_code_submission`. |
| **A1 Curriculum API** | [`curriculum.py`](file:///D:/Opportunity/backend/app/api/curriculum.py) | Added `_raise_if_domain_in_authoring` checking both `Domain` DB rows and `DOMAIN_REGISTRY` (`DomainStatus.AUTHORING_ONLY`) on `/curriculum/weeks` and `/curriculum/days/{week}/{day}`. |
| **A1 Understanding API** | [`understanding.py`](file:///D:/Opportunity/backend/app/api/understanding.py) | Added `_ensure_student_concept_published` on `/evidence`, `/record/{concept_id}`, `/feedback`, `/pedagogy/{concept_id}`, and filtered `/review/due` against published concepts. |
| **A1 Roadmap Assembly** | [`curriculum_assembly_service.py`](file:///D:/Opportunity/backend/app/services/curriculum_assembly_service.py) | Filtered authored roadmap days and concepts strictly by published status when `allow_draft=False`, falling back to outline phases when a week contains zero published days. |
| **A3 Grader & Schemas** | [`auto_grader_service.py`](file:///D:/Opportunity/backend/app/services/auto_grader_service.py), [`curriculum.py` (schemas)](file:///D:/Opportunity/backend/app/schemas/curriculum.py) | Replaced permissive/hardcoded `evaluate_spreadsheet_task` with explicit non-executable `status="unsupported"` (`passed=False`, `score=0.0`); added `"spreadsheet"` to `DayTaskResponse.language` `Literal`. |
| **A2 ConceptReader & Day Runner** | [`ConceptReader.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/ConceptReader.tsx), [`page.tsx` (Day Runner)](file:///D:/Opportunity/frontend/src/app/curriculum/day/[weekNum]/[dayNum]/page.tsx) | Fixed `hasPassed = hasQuickChecks && ...`; added explicit `"No Quick Checks Configured Yet"` review banner + `"Mark Concept Reviewed & Continue"` button; updated footer and Day Runner badges to distinguish **`Reviewed`** (0-QC) from **`Passed`** (`>=1` QC) without fabricating assessment credit. |
| **A3 Spreadsheet UI & Types** | [`curriculum.ts`](file:///D:/Opportunity/frontend/src/types/curriculum.ts), [`taskLanguage.ts`](file:///D:/Opportunity/frontend/src/lib/taskLanguage.ts), [`TaskCard.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/TaskCard.tsx), [`TopicPillarsModal.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/TopicPillarsModal.tsx) | Added `"spreadsheet"` runtime type/resolution/label; rendered guided non-executable Excel formula UI in `TaskCard` & `TopicPillarsModal` hiding `"Run Code"` / `"Auto-Grade & Submit"` / `"Python 3.13 Sandbox"` for `spreadsheet_analysis` tasks while supporting `"Save Formula Draft & Compare Reference"` (`submitTaskAttempt`). |
| **Regression Tests** | [`test_r14_batch_a_safety.py`](file:///D:/Opportunity/backend/tests/test_r14_batch_a_safety.py) + active-fixture `status="published"` updates in existing curriculum/sandbox/understanding tests | Added 4 dedicated Batch A safety test suites (`A1` week/day/concept/endpoint leakage & admin preservation, `A1` domain boundaries, `A2` 0-QC completion with zero CUI fabrication, `A3` spreadsheet non-execution & guided submission) and updated legacy active-curriculum fixtures that omitted `status="published"` (`test_curriculum_engine_phase1/2/5/6`, `test_lesson_format_phase3`, `test_multi_language_sandbox`, `test_multi_vector_tasks`, `test_phase3a_integrity`, `test_plans`, `test_quick_check_concurrency`, `test_understanding_engine_phase2`, `test_zero_paid_ai_compliance`, plus `test_phase2b_batch2_repairs.py` expectation for `"spreadsheet"`). |

---

## 3. Repair Verification Summary

### A1 — Publication Policy Impact on Live Clone DB (`opportunity.db` schema/data untouched)

- **D2 Python Developer:** `GET /curriculum/weeks?domain_id=2` returns **`[1, 2]`** only (`14` published days, `42` published concepts). All `168` `draft` days in Weeks `3–26` (and their `1,008` concepts) are hidden; `GET /curriculum/days/3/1?domain_id=2`, direct concept completion, and draft task attempt endpoints return **`404`**.
- **D3 Full Stack Web Developer:** `GET /curriculum/weeks?domain_id=3` returns **`[1, 2]`** only (`14` published days, `45` published concepts). All `168` `draft` days and `614` `draft` concepts are hidden; `GET /curriculum/days/3/1?domain_id=3` returns **`404`**.
- **D1 Java Developer & D4 Data Analyst:** Weeks `1–2` retain their `42` (Java) and `43` (Data Analyst) published concepts; Weeks `3–26` (whose days hold `status="published"` in DB while all concepts hold `status="draft"`) expose **`0` draft concepts**, and direct `complete`/`evidence`/`pedagogy` calls against draft concept IDs return **`404`**. *(Bulk unpublishing or authoring Weeks `3–26` rows in `opportunity.db` remains intentionally out of scope for Batch A per explicit no-DB-mutation rules.)*
- **Domain 5 (`AUTHORING_ONLY`) & Domains 6–10 (`COMING_SOON`):** Student `/curriculum/weeks?domain_id=5` returns **`400`**, `/curriculum/weeks?domain_id=6` returns **`200 []`**. Head Admin syllabus endpoints continue returning all weeks, days, and concepts across domains.

### A2 — Zero-Quick-Check Behavior Verified

- Verified on D2 Python `W2D1` and D4 Data Analyst `W1D2` in headless Chrome (`1440×900` & `390×844`):
  - Day Practice Tasks initially show `"Practice Tasks are Gated"`.
  - Opening any `0-QC` concept displays `"NO QUICK CHECKS CONFIGURED YET"` + `"Mark Concept Reviewed & Continue"` (never `"Concept Drill Completed"`).
  - Marking all concepts reviewed transitions badges to **`Reviewed`** (not **`Passed`**), unlocks Practice Tasks immediately, and creates **`0` `ConceptUnderstandingRecord`** and **`0` `UnderstandingAttemptHistory`** rows in the clone SQLite DB.

### A3 — Spreadsheet Exercise Safety Verified

- `GET /curriculum/days/1/2?domain_id=4` returns `language == "spreadsheet"` for `task_d4_w1d2`, while `py_w1d1`, `d1_w1d1`, and `da_w1d4` resolve to `"python"`, `"java"`, and `"sql"` respectively.
- Calling `POST /curriculum/tasks/{id}/run` or `/grade` (even with `language="python"`) returns HTTP `200` with `status == "unsupported"`, `passed == False`, never invokes `run_sandboxed_code`, and leaves CUI tables empty.
- Chrome UI (`1440×900` & `390×844`) displays `Spreadsheet Guided Exercise`, `Excel / Spreadsheet Formulas (Non-Executable Guided Mode)`, `Unlock Hint 1`, and `Save Formula Draft & Compare Reference`, revealing `REFERENCE SOLUTION & MODEL RUBRIC` cleanly on submission with zero `"Run Code"` / `"Python 3.13 Sandbox"` controls.

---

## 4. Automated Checks & Clone Browser Rehearsal

| Check | Command / Harness | Result |
|---|---|---|
| **TypeScript Type Check** | `cd D:\Opportunity\frontend; npx tsc --noEmit` | **PASS** (Exit code `0`, 0 errors) |
| **Next.js Production Build** | `cd D:\Opportunity\frontend; npm run build` | **PASS** (`38/38` routes built cleanly) |
| **Backend Pytest Suite** | `cd D:\Opportunity\backend; .\.venv\Scripts\python.exe -m pytest -q` | **PASS** (`486 passed, 2 warnings in 247.29s`) |
| **Isolated Clone Browser Verification** | `verify_r14_batch_a_cdp.py` (`127.0.0.1:8000` -> `qa_r14_batch_a_clone.db`, `localhost:3000`, `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False`, `1440×900` & `390×844`) | **PASS** (`0` console errors, `0` page errors, `0` mobile overflow; expected `404`s only on intentionally blocked draft `/days/3/1` route and uncurated `pedagogy` fallback) |

**Visual Screenshots Captured & Inspected (`r14_batch_a_evidence/`):**
- `01_d2_curriculum_published_only_1440.png` (D2 Python roadmap showing published content only)
- `02_d2_w2d1_0qc_concept_reader_1440.png` & `03_d2_w2d1_0qc_concept_reader_390.png` (`ConceptReader` 0-QC Lesson Review Mode at desktop & mobile without `"Concept Drill Completed"`)
- `04_d2_w2d1_unlocked_after_review_1440.png` (`3/3 Done` with **`Reviewed`** badges & unlocked tasks)
- `05_da_w1d2_spreadsheet_guided_1440.png`, `06_da_w1d2_spreadsheet_guided_390.png`, & `07_da_w1d2_spreadsheet_reference_unlocked_1440.png` (`Spreadsheet Guided Exercise` at desktop & mobile + unlocked reference formulas after draft save)

---

## 5. Safety, Database & Environment Confirmation

- **Live Main DB (`D:\Opportunity\backend\opportunity.db`):**
  - Pre- and Post-Batch-A Size: **`88,674,304` bytes**
  - Pre- and Post-Batch-A SHA-256: **`1666E14B3801738A4B16A8C7ADC3FCB8C259F0A60C6291B4FAACFFDC27C1F970`** (`db_unchanged = true`, cold backup preserved at `scratch\backups\opportunity_pre_phase2b_batch1.db`)
- **Services & Ports:** Clone servers (`8000`, `3000`) stopped (`{8000: False, 3000: False}`); Pilot services (`8001`, `3001`) running undisturbed (`{8001: True, 3001: True}`).
- **Environment Constraints:** `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False`, zero live migrations, zero bulk curriculum edits, zero external paid AI calls.

**Next Gate:** **R-14 Batch A is complete. Stopping here pending user review and explicit approval before beginning Batch B.**
