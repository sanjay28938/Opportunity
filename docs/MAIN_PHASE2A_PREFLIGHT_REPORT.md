# OpportunityAI Main — Phase 2A Safety, Preservation & Repair Preflight Report

**Project Root:** `D:\Opportunity`  
**Target Database Inspected (Read-Only `?mode=ro`):** `D:\Opportunity\backend\opportunity.db`  
**Baseline DB SHA-256:** `1666E14B3801738A4B16A8C7ADC3FCB8C259F0A60C6291B4FAACFFDC27C1F970`  
**Database Size:** `88,674,304` bytes  
**Git Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1` (`feat(learning): implement adaptive understanding and spaced revision`)  
**Safety Guarantee:** Zero edits to Main source files, `.env`, `opportunity.db`, Git index/commits, or `D:\Opportunity-Pilot`.

---

## 1. Git Inventory & Preservation Classification

`git status --porcelain=v1` reports **163 compact working-tree entries** (expanded `-uall` reaches `2,547` paths primarily due to untracked Chromium browser profiles under `scratch/`). Every entry falls into one of four triage categories:

### Category 1 — Existing Main Application Work (Preserve & Triage Carefully)
* **Backend Core & Config (`M`):** `backend/app/main.py`, `backend/app/config.py`, `backend/app/models/__init__.py`, `backend/app/models/curriculum.py`, `backend/app/api/{curriculum,deps,diagnostic,domains,plans,portfolio,understanding}.py`, `backend/app/schemas/{curriculum,diagnostic,domain,understanding}.py`.
* **Backend Curriculum Knowledge & Services (`M` & `??`):**
  * Modified (`M`): `backend/app/curriculum/{concept_knowledge,data_analyst_knowledge,full_curriculum_26w,pedagogy_registry,seed_26w,seed_authentic_data_analyst,seed_authentic_fullstack,seed_authentic_java}.py`; `backend/app/services/{auto_grader_service,batch_synthesis_service,code_runner_service,curriculum_assembly_service,curriculum_service,curriculum_splitter_service,diagnostic_service,profile_service,understanding_service}.py`.
  * Untracked New Modules (`??`):
    * Alembic: `backend/alembic/versions/024_practical_projects_and_student_portfolio.py`
    * Models: `backend/app/models/{badge,company,project,subscription}.py`
    * APIs: `backend/app/api/{adaptive,badges,college_intelligence,projects,recruitment,subscriptions,talent}.py`
    * Schemas: `backend/app/schemas/{adaptive,badge,college_intelligence,project,recruitment,subscription,talent}.py`
    * Services: `backend/app/services/{academic_intelligence_service,adaptive_learning_service,badge_service,domain_registry,portfolio_verification_service,project_registry,project_runner_service,project_service,project_storage_service,recruitment_service,subscription_service,talent_discovery_service}.py`
    * Knowledge/Seeders: `backend/app/curriculum/{fullstack_knowledge_engine,java_knowledge,python_knowledge,seed_authentic_python}.py`
* **Backend Test Suite Updates:** `backend/tests/conftest.py`, `test_curriculum_engine_phase6.py`, `test_data_analyst_authentic_curriculum.py` (`M`), plus 19 untracked `test_*.py` suites (`test_adaptive_learning_phase3e.py`, `test_archive_security.py`, `test_badges_and_profiles_phase4.py`, `test_college_intelligence_phase5.py`, `test_confidence_calibration.py`, `test_java_visualizers.py`, `test_multi_vector_tasks.py`, `test_pedagogy_registry.py`, `test_phase2a_curriculum.py`, `test_phase2b_tasks.py`, `test_phase3a_integrity.py`, `test_phase3b_beginner_experience.py`, `test_portfolio_verification.py`, `test_project_cui_bridge.py`, `test_project_registry.py`, `test_project_storage.py`, `test_quick_check_concurrency.py`, `test_recruitment_workflow.py`, `test_student_recruitment_prep.py`, `test_subscriptions_and_entitlements_phase7.py`, `test_talent_discovery_phase6.py`).
* **Frontend Application Routes & Components (`M` & `??`):**
  * Modified Pages (`M`): `frontend/src/app/(auth)/{login,signup}/page.tsx`, `curriculum/day/[weekNum]/[dayNum]/page.tsx`, `dashboard/page.tsx`, `diagnostic/{page,test/page,result/[id]/page}.tsx`, `onboarding/page.tsx`, `today/page.tsx`.
  * Untracked Pages (`??`): `frontend/src/app/{admin/hr-approvals,admin/shortlists,hr,portfolio,projects,recruitment,verify}/`.
  * Modified/New Components & Types: `AdminNav.tsx`, `Navbar.tsx`, `ConceptReader.tsx`, `SpacedReviewQueueCard.tsx`, `TaskCard.tsx`, `TopicPillarsModal.tsx`, `lib/api.ts`, `types/{curriculum,index,project,recruitment}.ts`, modified visualizers (`packA`–`packD`, `registry.tsx`), plus untracked `visualizers/packE/`, `weeks1to3Catalog.ts`, and `frontend/scripts/test-visualizers-dom.ts`.
* **Baseline Docs (`??`):** `docs/MAIN_APPLICATION_BASELINE_AUDIT.md`, plus `docs/audits/`.

### Category 2 — Pilot-Related Files Accidentally Present in Main (Separate / Remove from Main After Review)
| Path | Kind / Size | Reason Classified as Pilot Overlap |
|---|---|---|
| `start_pilot_mode.bat`, `start_pilot_mode.ps1` | Files (`698 B`, `4,513 B`) | Hardcodes `D:\Opportunity\scratch\acceptance_test_clone.db` on Main ports `8000`/`3000`. Pilot now lives independently in `D:\Opportunity-Pilot`. |
| `stop_pilot_mode.bat`, `stop_pilot_mode.ps1` | Files (`141 B`, `2,184 B`) | Companion stop scripts for Main-hosted Pilot launcher. |
| `backend/app/api/admin_pilot.py` | File (`13,813 B`) | Explicit Pilot 14-day cohort & 9-dimension feedback API (`/admin/pilot`). |
| `frontend/src/app/admin/pilot/` | Directory | Pilot cohort monitoring frontend page inside Main. |
| `frontend/src/components/curriculum/StudentPilotFeedbackWidget.tsx` | File (`15,078 B`) | Imported into `curriculum/day/[weekNum]/[dayNum]/page.tsx` for Pilot 14-day student feedback. |
| `docs/PILOT_ADMIN_MONITORING_CHECKLIST.md`, `PILOT_LOCAL_REHEARSAL_CHECKLIST.md`, `PILOT_READINESS_FINAL_REPORT.md`, `PILOT_REMAINING_BLOCKERS.md`, `PILOT_STUDENT_ONBOARDING_GUIDE.md` | Files (`4.8 KB–19.6 KB`) | Pilot operational checklists/guides duplicated in Main docs. |
| `backend/scripts/phase2a_curriculum_seeder.py`, `phase2b_task_remediator.py`, `curriculum_data_*.py`, `curriculum_tasks_*.py` (12 files) | Files (`19 KB–153 KB`) | 14-day Pilot curriculum & 73-task remediation scripts staged in Main before Pilot fork (evaluate before deleting—may contain reusable beginner Day 1–14 improvements). |

### Category 3 — Temporary / Generated Artifacts (Candidates for Later Cleanup After Approval)
| Path | Size | Reason Classified as Junk / Temp |
|---|---|---|
| `D:\Opportunity\opportunity.db` | **`0` B** | Empty accidental SQLite file created at repo root (real Main DB is `backend/opportunity.db`). |
| `backend/0])`, `backend/15).all()])`, `backend/2')` | **`0` B each** | Shell redirection typos in `backend/`. |
| `PID` | `52` B | PowerShell stdout redirection artifact at repo root. |
| `powershell.cmd` | `71` B | Temporary command wrapper at repo root. |
| `frontend/StatusCode` | `94` B | PowerShell HTTP response redirection file. |
| `scratch/chrome_login.html` | `0` B | Empty debug HTML dump. |
| `scratch/chrome_auto_profile/`, `chrome_dev_profile/`, `chrome_journey_profile/`, `chrome_suite_profile/`, `edge_dev_profile/` | Directories | Browser user-data caches expanding git status by >2,300 files. |
| `scratch/acceptance_test_clone.db`, `scratch/clone_opportunity.db` | `~88.6 MB`, `~88.2 MB` | Legacy acceptance DB clones from pre-split Pilot rehearsals. |

### Category 4 — Unknown or Potentially Valuable Work (Verify Before Keeping or Archiving)
* `scratch/` Python helper & audit scripts (~70 files: `audit_pilot_tasks.py`, `compile_full_audit_report.py`, `deep_audit_73_tasks.py`, `execute_all_73_reference_solutions.py`, `curriculum_quality_audit_phase_b.json`, etc.) — keep archived or move out of repo root once reviewed, as some contain useful static validators.
* `docs/audits/` subdirectory — inspect contents before triage.

---

## 2. Database Repair Preflight (`opportunity.db`)

### 2.1 Six Orphaned `task_hints` Records (`id` `1679`–`1684`)
* **PRAGMA Verification:** `PRAGMA foreign_key_check` returns **only** these 6 rows:
  * `id=1679..1681` (`hint_level` `1, 2, 3`) -> `task_id = 732` (`validate_and_process(request_id, tags)` -> `'ACCEPTED'/'REJECTED'`)
  * `id=1682..1684` (`hint_level` `1, 2, 3`) -> `task_id = 733` (`aggregate_valid_scores(scores)` -> `0.0` ZeroDivisionError guard)
* **Parent Inspection & Root Cause:**
  1. `day_tasks` has **`1,823` rows** (`id` `1..731` for Domains `1–4` = `185 + 182 + 182 + 182`, then a gap from `732..1823`, then `1824..2915` for Domains `5–10` = `182 × 6`). IDs `732` and `733` do **not** exist in `day_tasks`.
  2. Matching the hint strings against the codebase locates the **exact source** inside [`batch_synthesis_service.py`](file:///D:/Opportunity/backend/app/services/batch_synthesis_service.py#L525-L580) (template Python fallback drills).
  3. [`database.py`](file:///D:/Opportunity/backend/app/database.py) creates SQLite connections **without** enabling `PRAGMA foreign_keys = ON`. When those two earlier synthesized/temporary `day_tasks` rows (`732`, `733`) were deleted (part of removing old batch/seed rows `732..1823` prior to re-seeding Domains `5–10` at `1824..2915`), SQLite did not cascade `ON DELETE CASCADE` (`PRAGMA foreign_key_list(task_hints)`), stranding rows `1679..1684`.
* **Is Safe Restoration Possible?** **No (and unnecessary).** All 10 domains already possess their complete expected `day_tasks` rows (`731 + 1092 = 1823`), and recreating dummy `day_tasks` rows `732` and `733` would inject duplicate/stale tasks into an arbitrary `day_id`. `student_task_attempts` has only `3` rows (`task_id` `368`, `1`, `1`) — zero references to `732` or `733`.
* **Recommended Correction (Phase 2B, post-backup):**
  1. Archive/log the 6 rows (`id 1679..1684`) into a JSON backup artifact for auditability.
  2. Delete only `WHERE id IN (1679, 1680, 1681, 1682, 1683, 1684)` inside an explicit SQLite transaction (`PRAGMA foreign_key_check` verified empty afterward).
  3. Add an SQLAlchemy `@event.listens_for(Engine, "connect")` pragma hook (`PRAGMA foreign_keys=ON`) in `database.py` (with regression test) to prevent future orphan rows.

### 2.2 Alembic Revision Drift (`022` vs `023`, `024`, and `22` Un-Migrated Tables)
* **Current State:**
  * `alembic_version` stores **`022_add_profile_degree_duration_and_semester`**.
  * Migration `022` adds `degree_duration_years` and `current_semester` to `profiles` (present in DB).
  * Migration `023_adaptive_teaching_and_understanding.py` defines 5 tables (`concept_understanding_records`, `understanding_attempt_history`, `student_misconceptions`, `spaced_review_items`, `student_understanding_feedback`) — **all 5 exist in DB with identical columns to ORM**.
  * Migration `024_practical_projects_and_student_portfolio.py` defines 7 tables (`project_templates`, `student_projects`, `project_milestone_attempts`, `project_cui_evidence_ledger`, `project_reviews`, `project_credentials`, `project_credential_events`) — **all 7 exist in DB with identical columns to ORM**.
  * **Additional Discovery (`22` ORM tables have NO Alembic migration at all):** `badges`, `user_badges`, `companies`, `hr_access_requests`, `job_postings`, `candidate_invitations`, `candidate_applications`, `recruitment_requests`, `recruitment_shortlists`, `shortlist_candidates`, `recruitment_assessments`, `candidate_assessment_invites`, `recruitment_interviews`, `student_recruitment_preparations`, `student_recruitment_topic_progress`, `student_recruitment_mock_interviews`, `subscription_tiers`, `college_license_packages`, `user_subscriptions`, `entitlement_access_logs`, `student_attempt_task_snapshots`, and `student_pilot_feedback` **all exist in `opportunity.db`** (`82` DB tables = `80` ORM tables + `alembic_version` + `sqlite_sequence`).
  * **One Extra Column Drift:** `cohort_checkpoints` contains DB column `closed_at` not present on the current ORM model (`db_only=['closed_at']`).
* **Root Cause:** Recent models (Phases 2, 3D, 4, 6, 7, Pilot snapshots/feedback) were materialized directly via `Base.metadata.create_all(bind=engine)` (e.g., via setup scripts or `test_recruitment_workflow.py` importing live `engine`), bypassing Alembic revisions.
* **Recommended Safe Reconciliation Strategy (Phase 2B):**
  1. Never run raw `alembic upgrade head` against current state (it would throw `table already exists`).
  2. Cold-backup `opportunity.db`.
  3. Author clean idempotent migration `025_baseline_badges_recruitment_subscriptions_and_snapshots.py` (or `IF NOT EXISTS` table guards in `023`–`025` for clean empty DB bootstrap + existing live DB compatibility) capturing all `22` remaining ORM tables (and `cohort_checkpoints.closed_at` schema decision / `day_tasks.is_archived` if approved later).
  4. Verify `023`, `024`, and new head cleanly pass on BOTH: (a) a fresh empty SQLite DB running `alembic upgrade head` from zero, and (b) a clone of `opportunity.db` stamped to `024` then upgraded to `025`, asserting zero schema diff vs `Base.metadata`.

---

## 3. Zero-Paid-AI Dependency Audit

| Module / Caller | Current Provider & Condition | External API Required? | Deterministic Local Fallback | Can Run Without Paid API? | Risks of Disabling Gemini |
|---|---|---|---|---|---|
| [`gemini_client.py`](file:///D:/Opportunity/backend/app/ai/gemini_client.py) | Google `google-genai` SDK (`GEMINI_MODEL=gemini-3.8-flash` in `.env`) | **Yes** (`client.models.generate_content`) | None (raises `AIServiceError` / `AIValidationError`) | N/A (transport layer) | Callers handle fallback / mock branching |
| [`plan_service.py`](file:///D:/Opportunity/backend/app/services/plan_service.py#L158-L210) (`generate_plan`, `generate_and_save_plan`) | Calls `GeminiClient` unless `is_mock_mode_active()` is True | Optional (`AI_MOCK_MODE=False` calls Gemini) | Dual offline engines: `generate_mock_plan()` when `AI_MOCK_MODE=True`; `generate_template_plan()` (`source="template"`) on exception | **Yes** | Mock/template plans are formulaic; roadmap itself already uses deterministic [`curriculum_assembly_service.py`](file:///D:/Opportunity/backend/app/services/curriculum_assembly_service.py#L294) |
| [`hint_service.py`](file:///D:/Opportunity/backend/app/services/hint_service.py#L140-L169) (`request_hint_for_step`) | Calls `GeminiClient` unless `is_mock_mode_active()` is True | **Conditional!** Notice: if Gemini fails when `AI_MOCK_MODE=False`, raises **HTTP `503`** instead of falling back! | `generate_mock_hint()` **only** triggers when `is_mock_mode_active()` is `True` | **Yes (ONLY when `AI_MOCK_MODE=True` or refactored)** | Leaving `AI_MOCK_MODE=False` with removed API key breaks hints (`503`); enabling `AI_MOCK_MODE=True` makes hints deterministic (`generate_mock_hint`) |
| [`curriculum_assembly_service.py`](file:///D:/Opportunity/backend/app/services/curriculum_assembly_service.py#L247-L266) (`generate_intro_text`) | Checks `settings.GEMINI_API_KEY and not settings.AI_MOCK_MODE` *(note: does NOT call `is_mock_mode_active()`)* | Optional | Clean static 2-sentence deterministic intro prose | **Yes** | Minimal — static intro omits bespoke phrasing |
| [`recruitment_service.py`](file:///D:/Opportunity/backend/app/services/recruitment_service.py#L1667-L1688) (ATS resume summary) | Checks `settings.GEMINI_API_KEY and not is_mock_mode_active()` | Optional | Grounded deterministic summary (`summary = f"Detail-oriented {course_name} student..."`) | **Yes** | Low — slightly less varied resume phrasing; higher factual fidelity |
| **Curriculum Engine (`curriculum_service`, `diagnostic_service`, `adaptive_learning_service`, `understanding_service`, `badge_service`, `project_service`)** | Pure local SQLite + Python logic | **No** | N/A (100% deterministic) | **Yes** | Zero impact |

**Audit Conclusion:** 100% of core learning, diagnostic, adaptive, quiz, coding, project, and recruitment features can operate with **zero paid AI calls**. However, because `hint_service.py` raises `HTTP 503` if `GEMINI_API_KEY` is blank while `AI_MOCK_MODE=False`, disabling Gemini safely requires **enabling `AI_MOCK_MODE=True` consistently AND ensuring `curriculum_assembly_service.py` uses `is_mock_mode_active()`** (plus adding a clean local fallback on `hint_service.py` error paths).

---

## 4. Test Isolation Audit & Plan

| Test File | Current DB Binding | Risk Level Against Live DB | Isolation Strategy |
|---|---|---|---|
| [`test_recruitment_workflow.py`](file:///D:/Opportunity/backend/tests/test_recruitment_workflow.py#L7-L44) | Imports `SessionLocal`, `Base`, `engine` from `app.database`; calls `db.commit()` inserting fake colleges/companies/requests | **CRITICAL — Mutates live `opportunity.db`** | Refactor fixture to `tmp_path` SQLite + `app.dependency_overrides[get_db]` cleanly reset in `finally`. |
| [`test_data_analyst_authentic_curriculum.py`](file:///D:/Opportunity/backend/tests/test_data_analyst_authentic_curriculum.py#L6-L22) | Imports `SessionLocal` from `app.database` directly | **HIGH — Coupled to live `opportunity.db`** (currently read-only) | Mark or move to an explicit integration suite operating on a temporary SQLite clone, OR seed minimal domain fixtures in `tmp_path`. |
| [`test_phase2b_tasks.py`](file:///D:/Opportunity/backend/tests/test_phase2b_tasks.py#L31) | Hardcodes `DB_PATH = backend/opportunity.db` (`test_concept_ownership_against_live_db`, `test_student_task_attempts_preservation`, clones to `D:\Opportunity\scratch`) | **MEDIUM — Reads live DB & writes clones to repo `scratch/`** | Point clones to pytest `tmp_path` instead of repo `scratch/`, and allow configurable `TEST_DB_PATH` env override defaulting to an isolated clone in integration runs. |
| [`test_phase2a_curriculum.py`](file:///D:/Opportunity/backend/tests/test_phase2a_curriculum.py#L249) | Copies `opportunity.db` to `tmp_path` (safe write target, but requires live DB presence) | **LOW** | Keep optional skip/guard when running pure unit suites without `opportunity.db`. |
| [`test_phase5_modules.py`](file:///D:/Opportunity/backend/tests/test_phase5_modules.py#L234) | Imports `get_db` (uses `conftest.py` `client` override) | **SAFE** | Verify `conftest.py` always overrides `get_db`; zero live writes. |
| [`test_domain_builder_phase2.py`](file:///D:/Opportunity/backend/tests/test_domain_builder_phase2.py#L43), [`test_domain_builder_phase3.py`](file:///D:/Opportunity/backend/tests/test_domain_builder_phase3.py#L42) | Imports `TestingSessionLocal` from `conftest.py` (`sqlite:///:memory:`) | **SAFE** | Resolve SQLAlchemy `SAWarning` at `batch_synthesis_service.py:1208`. |
| Remaining 32 unit suites (`conftest.py`, `:memory:`, `tmp_path`) | Pure isolated engines | **SAFE (`318 / 318` pass)** | Note: [`tests/conftest.py`](file:///D:/Opportunity/backend/tests/conftest.py#L25) sets `settings.ALLOW_UNSAFE_HOST_EXECUTION = True` during pytest; restore cleanly per test or verify code-runner tests explicitly test `False` behavior too. |

---

## 5. Proposed Implementation Sequence (For Future Approval Only)

1. **Approval Gate A — Backup & Workspace Cleanup (Phase 2B):**
   - Cold-backup `D:\Opportunity\backend\opportunity.db` with SHA-256 verification.
   - Delete confirmed zero-byte / redirection temp junk (`opportunity.db`, `backend/0])`, `backend/15).all()])`, `backend/2')`, `PID`, `powershell.cmd`, `frontend/StatusCode`, legacy browser profile caches) ONLY after user confirmation of Category 3 list.
   - Triage Category 2 Pilot overlap files (`start_pilot_mode.*`, `admin_pilot.py`, `admin/pilot`, `StudentPilotFeedbackWidget`).
2. **Approval Gate B — Database Repair & Alembic Reconciliation:**
   - Remove the 6 orphaned `task_hints` rows (`1679..1684`) after archiving snapshot.
   - Enable `PRAGMA foreign_keys=ON` on SQLite engine connect in `database.py`.
   - Add migration `025` reconciling all existing post-`022` ORM tables and test both fresh `upgrade head` and clone stamp/upgrade.
3. **Approval Gate C — Test Isolation & Zero-Paid-AI Switch:**
   - Isolate `test_recruitment_workflow.py`, `test_data_analyst_authentic_curriculum.py`, and `test_phase2b_tasks.py` from live `opportunity.db`.
   - Enable `AI_MOCK_MODE=True`, unify `is_mock_mode_active()` checks across `curriculum_assembly_service.py`, add local error fallback in `hint_service.py`, and remove live paid key dependency from default execution.

---

## 6. Risks & Approval Requirements

* **No automated fixes executed in Phase 2A.** All actions above require explicit user sign-off before execution.
* Deleting `D:\Opportunity\backend\0])`-like files or removing `start_pilot_mode.*` requires reviewing whether any script still references `scratch\acceptance_test_clone.db`.
* Reconciling Alembic migrations requires verifying whether `cohort_checkpoints.closed_at` is deprecated or missing from `models/cohort.py` before altering columns.
