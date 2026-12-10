# OpportunityAI Main Application — Phase 1 Baseline Audit

**Audit Date:** 2026-12-07  
**Project Root Audited:** `D:\Opportunity`  
**Audit Mode:** Strictly Read-Only (`?mode=ro` database inspection; zero source edits; zero Main database writes; Pilot untouched on ports `8001` / `3001`)  
**Audited Database:** `D:\Opportunity\backend\opportunity.db` (`88,674,304` bytes)

---

## 1. Executive Summary & Verified Application Status

OpportunityAI Main (`D:\Opportunity`) is an ambitious fast-moving codebase currently suspended mid-integration across **three overlapping learning architectures**:

1. **Legacy 3/6/8-Month Plan Generator** (`plans`, `plan_steps`) coupled to `GeminiClient` or `mock_generator` / `template_generator`.
2. **26-Week Domain Curriculum Engine** (`curriculum_weeks`, `curriculum_days`, `concepts`, `quick_check_questions`, `day_tasks`, `task_hints`) with interactive visualizers and spaced review / understanding tracking.
3. **BCA/MCA Multi-Semester Engine & Adaptive Learning Suite** (`programs`, `curriculum_units`, `student_paths`, `student_path_sets`, `concept_understanding_records`, `spaced_review_items`, `project_templates`, `student_projects`, `badges`, `college_intelligence`).

### Current Runtime & Build State
- **Main Services (`8000` / `3000`):** Stopped (`0` active listeners on ports `8000` and `3000`). Pilot remains running independently on ports `8001` (PID `2540`) and `3001` (PID `13016`) inside `D:\Opportunity-Pilot`.
- **Frontend TypeScript Check:** `npx tsc --noEmit` in `D:\Opportunity\frontend` exited **`0`** (zero compile errors).
- **Frontend Production Artifact:** `D:\Opportunity\frontend\.next` and `.next\BUILD_ID` exist (unrebuilt in this read-only audit).
- **Frontend ESLint:** `npm run lint` exited **`1`** with an interactive ESLint setup prompt because ESLint is not configured.
- **Backend Isolated Test Suite:** **`318 / 318` tests passed** across 3 in-memory SQLite batches (`sqlite:///:memory:` / isolated fixtures). Five test files were excluded from execution during the read-only audit; inspection showed `test_recruitment_workflow.py` and `test_data_analyst_authentic_curriculum.py` bind directly to `app.database.SessionLocal` (`opportunity.db`), whereas `test_confidence_calibration.py`, `test_multi_vector_tasks.py`, and `test_quick_check_concurrency.py` use isolated `tmp_path` SQLite files.

---

## 2. Database & Git Safety Status

### 2.1 Git & Working-Tree Hygiene
- **Active Branch:** `integration/phase1-phase2-mastery`
- **HEAD Commit:** `02fa0a1` — `feat(learning): implement adaptive understanding and spaced revision`
- **Other Branches Present:** `feature/unslop-ui-redesign`, `main`
- **Dirty Working Tree:** `60+` modified tracked files and `50+` untracked files/directories, including:
  - Uncommitted backend API modules (`adaptive.py`, `admin_pilot.py`, `badges.py`, `college_intelligence.py`, `projects.py`, `recruitment.py`, `subscriptions.py`, `talent.py`)
  - Uncommitted frontend routes (`app/admin/pilot/`, `app/admin/hr-approvals/`, `app/admin/shortlists/`, `app/hr/`, `app/portfolio/`, `app/projects/`, `app/recruitment/`, `app/verify/`)
  - Pilot launcher scripts sitting inside Main (`start_pilot_mode.*`, `stop_pilot_mode.*`) that point to `D:\Opportunity\scratch\acceptance_test_clone.db` and ports `8000`/`3000`
  - Leftover zero-byte / shell redirection temp clutter in `D:\Opportunity`: `D:\Opportunity\opportunity.db` (`0` bytes), `PID`, `powershell.cmd`, `backend/0])`, `backend/15).all()])`, `backend/2')`, `frontend/StatusCode`, `frontend/chrome_*_profile`.

### 2.2 Main Database Integrity (`D:\Opportunity\backend\opportunity.db`)
- **SQLite Integrity (`PRAGMA integrity_check`):** `ok`
- **Total Tables:** `81`
- **Foreign Key Violations (`PRAGMA foreign_key_check`):** **`6` orphaned rows** in `task_hints` (`id` `1679` through `1684`) pointing to missing `day_tasks` records.
- **Alembic Schema Drift:** `alembic_version` currently reports **`022_add_profile_degree_duration_and_semester`**, yet migrations `023_adaptive_teaching_and_understanding.py` and `024_practical_projects_and_student_portfolio.py` tables (`concept_understanding_records`, `understanding_attempt_history`, `spaced_review_items`, `project_templates`, `student_projects`, `project_credentials`) **already exist inside `opportunity.db`**. Running `alembic upgrade head` blindly would fail unless stamped or reconciled carefully.

### 2.3 Exact Database Row Counts (Read-Only Query)
| Entity / Table | Count | Notes / Breakdown |
|---|---:|---|
| `users` | `113` | `student=60`, `head_admin=24`, `hr=20`, `hr_pending=6`, `college_admin=3` |
| `colleges` | `45` | Includes test-generated records (e.g., `recruitment_workflow` runs) |
| `programs` | `2` | `BCA` (3-year), `MCA` (2-year) |
| `college_program_settings` | `2` | Minimal college program configuration |
| `domains` | `10` | Domains `1–4` active (`published`), Domain `5` `authoring_only`, Domains `6–10` `coming_soon` |
| `skills` | `36` | Shared domain skill catalog |
| `profiles` | `52` | **`0 / 52`** have `current_semester` or `degree_duration_years` populated (`52` `NULL`) |
| `plans` / `plan_steps` | `23` / `458` | Legacy study plans |
| `curriculum_weeks` | `260` | `10` domains × `26` weeks |
| `curriculum_days` | `1,820` | `10` domains × `182` days |
| `curriculum_units` | `104` | Only Domains `1–4` (`26` units each: `9` essential, `10` standard, `7` deep) |
| `concepts` | `6,480` | `published=1,180`, `draft=1,767`, `coming_soon=2,730`, `authoring_only=546`, `archived=257` |
| `quick_check_questions` | `8,842` | Across concept layers |
| `day_tasks` | `1,823` | **Schema lacks `is_archived` column**; `241 / 1,823` contain Markdown (`###` or backticks) |
| `task_hints` | `1,569` | Includes `6` orphaned rows (`1679..1684`) |
| `student_paths` | `16` | `domain 1:1, 2:3, 3:10, 4:2`; `program 1 (BCA):13`, `program 2 (MCA):3` |
| `student_path_sets` | `40` | Multi-semester allocation sets |
| `concept_understanding_records` | `36` | All `VERIFIED_MASTERED` / `intermediate` |
| `understanding_attempt_history` | `0` | Empty in live Main DB |
| `spaced_review_items` | `0` | Empty in live Main DB |
| `badges` | `0` | Empty in live Main DB |
| `project_templates` / `student_projects` | `18` / `18` | **All `18` templates belong strictly to `domain_id=1` (Java)** |
| `companies` / `recruitment_requests` | `20` / `37` | Populated (note: `test_recruitment_workflow.py` mutates live DB) |
| `audit_logs` | `126` | Administrative audit records |

---

## 3. Existing Working Features

### 3.1 Verified Backend Core (`318 / 318` Isolated Tests Passing)
All 27 FastAPI routers are cleanly wired in [`backend/app/main.py`](file:///d:/Opportunity/backend/app/main.py), with security headers middleware and scheduler startup recovery:
- **Batch 1 (`83 passed in 7.59s`):** Adaptive allocation (`test_adaptive_allocation_engine_phase1.py`), adaptive learning (`test_adaptive_learning_phase3e.py`), understanding engine (`test_understanding_engine_phase2.py`), curriculum splitter (`test_curriculum_splitter_phase1.py`), multi-semester onboarding (`test_multi_semester_onboarding_phase2.py`), badges & profiles (`test_badges_and_profiles_phase4.py`), and college intelligence (`test_college_intelligence_phase5.py`).
- **Batch 2 (`125 passed in 55.42s`):** Auth, profiles, legacy plans, roles/colleges, admin syllabus, curriculum engine Phases 1–6, AI client & mock mode, project registry, and subscriptions/entitlements Phase 7.
- **Batch 3 (`110 passed in 67.74s`):** Java visualizers, pedagogy registry, Phase 3A/3B/4/5 curriculum integrity & beginner experience, rollover admin, portfolio verification, CUI project bridge, project storage, student recruitment prep, talent discovery, and domain builder Phases 2–3 (emits 1 SQLAlchemy `SAWarning` at `batch_synthesis_service.py:1208`).

### 3.2 Authentication, Roles, Onboarding & Spaced Review Components
- Role-based access control exists across `student`, `college_admin`, `head_admin`, and `hr`/`hr_pending` (`test_roles_and_colleges.py` passes).
- Frontend includes `SpacedReviewQueueCard.tsx` (wired into `app/curriculum/page.tsx`), `UnderstandingPulse.tsx` (wired into `ConceptReader.tsx` and `app/curriculum/day/[weekNum]/[dayNum]/page.tsx`), `ConceptReader.tsx` with 3-tier pedagogy tabs + "Go Deeper" tabs, and `40` visualizer TSX components across `packA..packE`.
- `config.py` defaults `ALLOW_UNSAFE_HOST_EXECUTION = False`, while `tests/conftest.py:25` temporarily overrides it to `True` only during in-memory unit test execution.

---

## 4. Incomplete, Broken, or Mismatched Features

### 4.1 Curriculum Publication & Beginner Pedagogy Mismatches in `opportunity.db`
| Domain ID & Name | Published Weeks | Published Days | Draft / Authoring / Coming Soon | Key Quality Defects Observed |
|---|---:|---:|---|---|
| **1 — Java Developer** | `26` | `182` | `0` | `573` concepts, `546` QCs (`< 1` QC/concept avg); W1D1 Task `#550` is *"JVM Architecture & System Environment Diagnostic Tool"* (enterprise-level pre-beginner task); `d1_w1d1_c1` has `[]` inline visual block. |
| **2 — Python Developer** | `26` | **`14`** | **`168` `draft` days** (`1,032` concepts, `2,088` QCs, `168` tasks) | Only Weeks 1–2 published (`14` days, `17` tasks). W1D1 still exposes 2 legacy advanced tasks: `#1 Predict Output: CPython Stack Frames & Object Identity` and `#2 Defensive Sensor Telemetry Normalizer`. `py_w1d1_setup_runtime` has `[]` visual blocks. |
| **3 — Full Stack Web Developer** | `26` | **`14`** | **`168` `draft` days** (`614` concepts, `1,228` QCs, `168` tasks) | Only Weeks 1–2 published; W3D1 (`draft`) reads `"Day 15: Setup, variables and data types"`, showing mismatched progression ordering. |
| **4 — Data Analyst** | `26` | `182` | `0` | `716` concepts, `1,354` QCs, `182` tasks. W1D1 Task `#368` is *"SaaS Unit Economics & Core Financial KPI Calculation Engine"* — pre-beginner friction for 1st-year BCA students. |
| **5 — Forward Deployed Engineer** | `0` (`26` authoring) | `0` | `14` `authoring_only` + `168` `draft` | Incomplete QCs (`0` QCs on `fde_v2_w1d1_*`). |
| **6–10** (Backend, Data Scientist, AI/ML, Data Engineer, UI/UX) | `0` | `0` | `26` `coming_soon` weeks (`182` days) each | Skeleton `coming_soon` tracks; unenrollable. |

### 4.2 Disconnected Backend Engines vs. Frontend UI
- **Orphaned Frontend API Clients:** [`frontend/src/lib/api.ts`](file:///d:/Opportunity/frontend/src/lib/api.ts) defines `adaptiveApi` (`/adaptive/*`), `badgesApi` (`/badges/*`), and `collegeIntelligenceApi` (`/college-intelligence/*`), **yet `0` pages or components in `frontend/src` call them** (except `api.ts` definitions themselves). No frontend code calls `/student-paths` routes.
- **BCA/MCA Semester Inputs Missing from Onboarding:** [`onboarding/page.tsx`](file:///d:/Opportunity/frontend/src/app/onboarding/page.tsx#L245-L340) captures `course` (`"BCA"` / `"MCA"`), `yearOfStudy`, and `durationMonths` (`>= 5`), **but omits `current_semester` and `degree_duration_years`** (confirming why `52 / 52` rows in `profiles` have `NULL` for both columns).
- **Project Portfolio Gap:** `project_templates` has `18` templates exclusively for `domain_id=1` (Java); Domains 2–4 have **zero** project templates in `opportunity.db`.

### 4.3 Unreconciled UI, Rendering & Bright-Theme Defects (Present in Main)
1. **Raw Markdown in Engineering Tasks:** `241 / 1,823` `day_tasks` use Markdown (`###`, backticks, lists), while [`TaskCard.tsx`](file:///d:/Opportunity/frontend/src/components/curriculum/TaskCard.tsx#L370) renders `{task.statement}` inside a `<p className="... whitespace-pre-line">` element with **zero Markdown parser** (no Markdown library exists in `frontend/package.json`).
2. **Visualizer State Desync on Concept Navigation:** [`ConceptReader.tsx`](file:///d:/Opportunity/frontend/src/components/curriculum/ConceptReader.tsx#L468-L474) mounts `<VisualizerHost>` without a `key` prop tied to `concept.id`/`visualizerId`, and [`VisualizerHost.tsx`](file:///d:/Opportunity/frontend/src/components/curriculum/visualizers/VisualizerHost.tsx#L46-L57) initializes `currentStepIndex` and `mergedParams` only in `useState` without a `useEffect` reset when props change.
3. **Direct Violations of [`DESIGN_SYSTEM.md`](file:///d:/Opportunity/DESIGN_SYSTEM.md) Bright-Light Mandate:**
   - [`VisualizerHost.tsx`](file:///d:/Opportunity/frontend/src/components/curriculum/visualizers/VisualizerHost.tsx#L178-L380) renders a **full dark-mode shell** (`bg-slate-950`, `bg-slate-900`, `border-slate-800`, `text-white`).
   - [`ConceptReader.tsx`](file:///d:/Opportunity/frontend/src/components/curriculum/ConceptReader.tsx#L441) renders Console Output in `bg-slate-900 border-slate-800 text-slate-100`.
   - Dark Tailwind utility classes (`dark:bg-*` / `dark:text-*`) exist in `app/portfolio/page.tsx`, `app/projects/page.tsx`, `app/projects/[slug]/page.tsx`, `app/verify/[credential_id]/page.tsx`, and `components/curriculum/visualizers/packA/CodeTraceVisualizer.tsx`.
4. **Legacy Plan Route Coupling:** `app/plan/[id]/syllabus/page.tsx` remains wired to the legacy 6-month `Plan` string-matching flow rather than unified with `curriculum_units` / `student_paths`.
5. **Pilot Artifacts Mixed into Main:** `StudentPilotFeedbackWidget` is embedded directly inside `app/curriculum/day/[weekNum]/[dayNum]/page.tsx`, and `admin_pilot.py` + `start_pilot_mode.*` sit uncommitted in Main.

### 4.4 Paid External AI & Execution Environment Issues
- **Live Paid Gemini Key Configured:** [`backend/.env`](file:///d:/Opportunity/backend/.env) defines a live `GEMINI_API_KEY`, `GEMINI_MODEL=gemini-3.8-flash`, and omits `AI_MOCK_MODE=true`. Five backend services invoke `GeminiClient` (`plan_service`, `hint_service`, `curriculum_assembly_service`, `recruitment_service`, `batch_synthesis_service`).
- **`day_tasks` Missing `is_archived`:** Unlike Pilot remediation patterns, Main's `day_tasks` table does not yet have an `is_archived` column, making non-destructive task retirement harder.

---

## 5. Architecture Assessment & Gap Analysis vs. Product Vision

| Product Vision Pillar | Current Main State | Gap Severity |
|---|---|---|
| **Zero-Paid-AI & Local-First Operation** | Live `GEMINI_API_KEY` active with `AI_MOCK_MODE` off; `plan_service`, `hint_service`, and curriculum/recruitment services call Gemini first and fall back only on error or mock mode. | **Critical** |
| **BCA (3-yr / 6-sem) & MCA (2-yr / 4-sem) Multi-Semester Paths** | Backend `programs` (`BCA`/`MCA`), `curriculum_units` (`104` for Domains `1–4`), `student_paths`, and `adaptive_allocation_service` exist and pass `83` unit tests; **frontend onboarding (`current_semester`/`degree_duration_years`), student-path UI, and college program settings are completely unwired (`0 / 52` profiles have semester fields; `programApi` & `adaptiveApi` have 0 UI callers).** | **High** |
| **Beginner-to-Mastery Pedagogy Across Active Domains** | Only Domains `1–4` have curriculum units; Python (`2`) & Full Stack (`3`) stop at Day `14` `published` (Days `15–182` stuck in `draft`); Java (`1`) & Data Analyst (`4`) W1D1 tasks assume prior production familiarity; FDE (`5`) is incomplete `authoring_only`; Domains `6–10` are `coming_soon` skeletons. | **High** |
| **Adaptive Understanding & Spaced Mastery Loop** | `ConceptUnderstandingRecord` / `SpacedReviewQueueCard` / `UnderstandingPulse` exist, **but** live `spaced_review_items`, `understanding_attempt_history`, and `badges` all have `0` rows, and `/adaptive` + `/badges` UI flows are unbuilt. | **Medium–High** |
| **Universal Bright Light UI (`DESIGN_SYSTEM.md`)** | `VisualizerHost.tsx`, `ConceptReader.tsx` console block, 4 new route pages, and `CodeTraceVisualizer.tsx` violate the strict zero-dark-surface rule; `TaskCard.tsx` fails to render Markdown; ESLint is unconfigured. | **High** |
| **Safe Sandboxed Code Execution** | `ALLOW_UNSAFE_HOST_EXECUTION=False` in `.env`/`config.py`, while `tests/conftest.py:25` forces it `True` in tests; Docker availability on the host requires explicit verification before relying on container execution. | **Medium** |

---

## 6. Prioritized Multi-Phase Roadmap

1. **Phase 2 — Workspace Hygiene, DB Stabilization & Zero-Paid-AI Switch (Foundation)**
   - Clean zero-byte/redirect temp artifacts, isolate or remove Pilot launcher scripts from Main, configure ESLint cleanly.
   - Reconcile Alembic `022` vs `023/024` schema drift and repair the `6` orphaned `task_hints` rows (`1679..1684`) via cold backup + safe migration script.
   - Refactor `test_recruitment_workflow.py` and `test_data_analyst_authentic_curriculum.py` off live `SessionLocal` onto isolated `tmp_path` / `:memory:` fixtures.
   - Enforce local deterministic execution by enabling `AI_MOCK_MODE=true`, removing/isolating paid API key usage from default paths, and confirming deterministic hints/plans without external network calls.
2. **Phase 3 — Unified BCA/MCA Semester Onboarding & Adaptive Path UI**
   - Add `degree_duration_years` and `current_semester` (BCA Sem `1–6`, MCA Sem `1–4`) into `onboarding/page.tsx` and wire `student_paths`, `/adaptive`, `/badges`, and `/college-intelligence` endpoints into student and college-admin dashboards.
   - Deprecate or merge the legacy `Plan` (`plan/[id]/syllabus`) path cleanly into the unified semester-aware roadmap without breaking existing `plans` rows.
3. **Phase 4 — Active Domain Content Audit, Publishing & Beginner Calibration**
   - Add non-destructive `day_tasks.is_archived` support.
   - Inspect and remediate Python (`168` `draft` days) and Full Stack (`168` `draft` days + W3D1 ordering), audit Java & Data Analyst Week 1–2 beginner tasks/QCs/inline visuals, and expand `project_templates` beyond Java (`domain_id=1`) to Domains 2–4.
   - Clarify roadmap scope for FDE (Domain 5) and Domains 6–10.
4. **Phase 5 — Frontend Educational UX & Bright UI Compliance**
   - Add lightweight safe Markdown rendering in `TaskCard.tsx` (matching Pilot quality without regressing Main design tokens).
   - Add prop-sync / keying fixes to `VisualizerHost.tsx` & `ConceptReader.tsx`, and refactor dark surfaces (`VisualizerHost`, `ConceptReader` console card, `portfolio`, `projects`, `verify`, `CodeTraceVisualizer`) to comply 100% with `DESIGN_SYSTEM.md`.
5. **Phase 6 — End-to-End Browser Verification & Production Hardening**
   - Full role-based browser E2E checks (Student BCA Sem 1–6 / MCA Sem 1–4, College Admin, Head Admin, HR) on isolated clone first, then Main production build (`npm run build`).

---

## 7. Recommended Phase 2 Starting Point

Start with **Phase 2 (Stabilization, DB Hygiene & Zero-Paid-AI Enforcement)** as a focused, strictly scoped change set before building any new UI or curriculum features:
1. Create a verified cold backup of `D:\Opportunity\backend\opportunity.db` before touching anything.
2. Inspect uncommitted changes (`git status` / diff review with user decision on keeping vs separating Pilot files like `start_pilot_mode.*` and `admin_pilot.py`).
3. Fix the `6` orphaned `task_hints` rows (`1679..1684`), align `alembic_version` cleanly with the already-present `023`/`024` tables, and eliminate `SAWarning` in `batch_synthesis_service.py:1208`.
4. Isolate `test_recruitment_workflow.py` and `test_data_analyst_authentic_curriculum.py` so the full `pytest` suite can run safely without ever touching live `opportunity.db`.
5. Switch default configuration and AI services to verified zero-paid-API deterministic operation (`AI_MOCK_MODE=True` + audit all `GeminiClient` callers so zero paid calls occur).

---

## 8. Key Risks & Dependencies

1. **Live Database Contamination Risk via Pytest:** Running plain `pytest` right now would execute `test_recruitment_workflow.py` directly against `D:\Opportunity\backend\opportunity.db`, inserting fake colleges/companies/requests into the live database.
2. **Alembic Migration Breakage:** Running `alembic upgrade head` while `alembic_version` says `022` and `023/024` tables already exist risks `table already exists` failures.
3. **Unintended Paid Gemini API Usage:** Live `GEMINI_API_KEY` is present in `backend/.env` with `AI_MOCK_MODE` unset; any endpoint triggering `GeminiClient` (`plan_service`, `hint_service`, `curriculum_assembly_service`, `recruitment_service`, `batch_synthesis_service`) can incur external API requests/quota failures until disabled.
4. **Code Execution Sandbox Dependency:** With `ALLOW_UNSAFE_HOST_EXECUTION=False`, server-side code execution depends on Docker availability (`is_docker_available()`). If Docker Desktop/daemon is absent or stopped during student testing, code tasks must degrade cleanly rather than silently bypassing host restrictions.
5. **Dirty Git Branch State (`02fa0a1`):** Mixing uncommitted Main Phase 3–7 features with Pilot files (`start_pilot_mode.*`, `StudentPilotFeedbackWidget`) risks accidental cross-contamination or lost work if cleanup is done without explicit triage.
