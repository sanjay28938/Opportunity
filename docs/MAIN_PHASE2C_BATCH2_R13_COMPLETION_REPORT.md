# OpportunityAI Main — Phase 2C Batch 2: `R-13` Completion Report

**Scope:** `R-13` — BCA/MCA Semester-Aware Onboarding  
**Target Workspace:** `D:\Opportunity`  
**Git Branch:** `integration/phase1-phase2-mastery`  
**Status:** **COMPLETE**  

---

## 1. Audit Findings

### Root Cause of `NULL` `current_semester` and `degree_duration_years`
- **Database inspection (read-only on `D:\Opportunity\backend\opportunity.db`)** confirmed `52 / 52` rows in `profiles` had `current_semester = NULL` and `degree_duration_years = NULL`.
- Although ORM columns (`app/models/profile.py`), Pydantic validation (`app/schemas/profile.py`), and `upsert_profile` (`app/services/profile_service.py`) already existed in backend code, **`D:\Opportunity\frontend\src\app\onboarding\page.tsx`** and **`D:\Opportunity\frontend\src\types\index.ts`** never collected or sent `current_semester`, `degree_duration_years`, `hours_per_week` (it hardcoded `15`), or `starting_knowledge` (only collecting `course` and `year_of_study` with a default Year `1`).
- Backend `upsert_profile` preserved `None` whenever `current_semester` was omitted (zero formula fabrication), leaving all existing student profiles with `NULL` semester metadata.

### Secondary Integration Gaps Found
- `ProfileUpsertRequest.hours_per_week` allowed `1–60` instead of enforcing `5–30`.
- Switching degrees (`BCA` -> `MCA`) on the frontend could not reset an invalid semester (`5` or `6`) because semester selection was absent; on the backend, omitting `current_semester` during a degree switch preserved an out-of-range semester if previously saved.
- `starting_knowledge` (`Beginner`, `Intermediate`, `Advanced`, `Master`), `usable_weeks_per_semester` (`16–20`, default `18`), `remaining_semesters`, and `available_study_hours_per_semester` were not surfaced in `/profile`, `/onboarding`, `/diagnostic`, `GET /curriculum/path`, or `POST /plans/generate`.

---

## 2. Schema & Persistence Decisions (Zero-Migration Strategy)

- **Zero DB Schema Changes / Zero Migrations:** Live `opportunity.db` and `qa_10domain_clone.db` remain un-migrated per Section 4 boundaries; adding unmigrated ORM columns to `Profile` would break queries against existing tables.
- **Preserved Authoritative Columns:** Existing `profiles` columns (`course`, `year_of_study`, `degree_duration_years`, `current_semester`, `hours_per_week`, `skills`, `self_rated_skills`, `interests`, `duration_months`, `short_goal`) were reused cleanly with no duplicate profile columns or parallel onboarding paths.
- **Zero Formula Fabrication for Legacy Profiles:** Legacy profiles with `current_semester = NULL` remain `None` when retrieved or updated without semester confirmation. On `/onboarding`, legacy students with missing semester see an explicit *"Confirm Your Current Semester"* notice with no semester button pre-selected.
- **Non-Intrusive Academic Context Storage:** Onboarding `starting_knowledge` (`Beginner | Intermediate | Advanced | Master`) and `usable_weeks_per_semester` (`16–20`, default `18`) are persisted using existing `AuditLog` (`action = "PROFILE_ACADEMIC_CONTEXT"`) and dynamically enriched on `ProfileResponse`, `OnboardingStatusResponse`, `StudentPathResponse` (`GET /curriculum/path`), and `plan_service` (`POST /plans/generate`) without altering table schemas or polluting `skills` / `interests` / `self_rated_skills`.
- **Legacy Read Tolerance:** `ProfileUpsertRequest` strictly enforces `5 <= hours_per_week <= 30`, while `ProfileResponse.hours_per_week` accepts existing integer values so legacy DB rows remain readable.

---

## 3. Files Changed

### Backend (`D:\Opportunity\backend`)
- **`app/schemas/profile.py`**: Added `StartingKnowledgeLevel`, `usable_weeks_per_semester` (`16–20`), strict `hours_per_week` (`5–30`), case-insensitive `starting_knowledge` validator, BCA/MCA semester->year sync (`(sem + 1) // 2`), and academic metrics fields on `ProfileResponse` & `OnboardingStatusResponse`.
- **`app/services/profile_service.py`**: Added `detect_degree_program`, `compute_semester_planning_metrics`, `get_profile_academic_context`, `_save_profile_academic_context`, and `serialize_profile_with_context`. Updated `upsert_profile` to validate degree/semester switches (resetting out-of-range previous semester to `None` instead of fabricating Semester `1`), sync `year_of_study` when `current_semester` is confirmed or preserved, preserve valid existing fields on partial updates, and feed synchronized `year_of_study` into `generate_student_path`.
- **`app/api/profiles.py`**: Updated `GET /profile`, `PUT /profile`, and `POST /profile/change-domain` to return `ProfileResponse(**profile_service.serialize_profile_with_context(db, profile))`.
- **`app/schemas/curriculum.py` & `app/services/curriculum_service.py`**: Added `current_semester`, `degree_duration_years`, `total_semesters`, `remaining_semesters`, `weekly_study_hours`, `usable_weeks_per_semester`, `available_study_hours_per_semester`, `calendar_months_per_semester` (`6`), `calendar_weeks_per_semester` (`26`), and `starting_knowledge` to `StudentPathResponse` and `get_student_path_summary`.
- **`app/services/plan_service.py`, `app/prompts/plan_prompt.py` & `app/services/curriculum_assembly_service.py`**: Wired academic context into `generate_and_save_plan` (`starting_knowledge` fallback when no `DiagnosticTest` exists), `build_plan_user_prompt`, and `STARTING_LEVEL_OFFSETS["master"] = 18`.
- **`tests/test_r13_semester_onboarding.py`**: Added comprehensive regression & boundary suite for R-13.

### Frontend (`D:\Opportunity\frontend`)
- **`src/types/index.ts`**: Added `StartingKnowledgeLevel` and semester planning fields on `Profile` and `ProfilePayload`.
- **`src/lib/api.ts`**: Extended `getOnboardingStatus()` return type cleanly.
- **`src/app/onboarding/page.tsx`**: Rebuilt Step 1, Step 4, and Step 5 with:
  - Degree cards (`BCA`: 3 Years / 6 Semesters; `MCA`: 2 Years / 4 Semesters).
  - Constrained Current Semester selector (`1–6` for BCA, `1–4` for MCA) with automatic reset + notice if switching degrees invalidates the selected semester.
  - Weekly Study Hours (`5–30`) slider & numeric input + Usable Study Weeks (`16–20`, default `18`) slider with live `available_study_hours = usable_weeks * weekly_hours` and `remaining_semesters` calculations.
  - 4-level Starting Knowledge selector (`Beginner`, `Intermediate`, `Advanced`, `Master`).
  - Legacy profile protection (never assigns Semester `1` silently; displays explicit confirmation banner when `current_semester` is `null`, preserves valid existing saved fields).
- **`src/app/profile/page.tsx` & `src/app/diagnostic/page.tsx`**: Displayed persisted degree, semester, remaining semesters, weekly hours, usable weeks capacity, and starting knowledge badge (consistent with bright-only `R-09` styling).

---

## 4. Verification Results

### Automated Backend Suite (`pytest`)
- **Command:** `cd D:\Opportunity\backend; .\.venv\Scripts\python.exe -m pytest -q`
- **Result:** **`482 passed, 1 warning`** in `282.67s` (isolated SQLite in-memory database), including all tests in:
  - `tests/test_r13_semester_onboarding.py` (BCA `1–6`, MCA `1–4`, invalid Sem `7`/`5`, degree-switch reset without Semester `1` fabrication, weekly hours `<5` / `>30` & usable weeks `<16` / `>20`, all 4 `starting_knowledge` values + invalid level rejection, legacy `NULL` fields preservation, valid partial update preservation, `GET /curriculum/path` and `POST /plans/generate` integration)
  - `tests/test_profiles.py`, `tests/test_onboarding_phase2.py`, `tests/test_multi_semester_onboarding_phase2.py`.

### Frontend TypeScript & Production Build
- **`npx tsc --noEmit` (`D:\Opportunity\frontend`)**: Exit code **`0`** (`0` errors).
- **`npm run build` (`D:\Opportunity\frontend`)**: Exit code **`0`**, compiled cleanly across all **38** static/dynamic routes (`/onboarding`, `/profile`, `/diagnostic`, etc.).

### Isolated Headless Chrome CDP Verification (`verify_r13_onboarding.py`)
Verified against isolated clone (`127.0.0.1:8000` -> `qa_10domain_clone.db`, `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False`) and production build (`http://localhost:3000`):

| Verification Case | Viewport | Result |
| :--- | :---: | :--- |
| New user signup & BCA Semesters `1–6` (`bcaSemCount === 6`) | `1440×900` | PASS |
| Switching `BCA Sem 6` -> `MCA` resets selection & limits to `1–4` (`anyPressedSemAfterSwitch === false`, `switchNotice === true`) | `1440×900` | PASS |
| Weekly hours `4` rejected client-side on Step 1 (`rejectedLowHours === true`, stays on Step 1) | `1440×900` | PASS |
| Onboarding Step 1 Bright-Only & Responsive Check (`darkCount === 0`, `colorScheme === "light"`, `overflowX === false`) | `1440×900` & `390×844` (`390/390`) | PASS |
| Full Step 1 -> Step 5 submission (`MCA`, `Sem 3`, `18 hrs/wk`, `18 usable wks`, `Advanced`, `Java Developer`) -> `/diagnostic` | `1440×900` | PASS |
| `/profile` persistence reload (`MCA (Semester 3 of 4)`, `18 hrs/week`, `324 hrs/sem`, `2 semesters remaining`, `Starting Knowledge: Advanced`) | `1440×900` | PASS |
| Existing legacy student (`qa_dom2_py@example.com`, `current_semester = NULL`) shows confirmation banner & `pressedSemesters === []` | `1440×900` | PASS |
| Console / Page / Unexpected 4xx Network Errors | Both | `0` errors |

- **Captured Visual Evidence (`scratch\r13_evidence\`):** `after_r13_onboarding_step1_desktop.png`, `after_r13_onboarding_step1_mobile.png`, `after_r13_step4_calibration.png`, `after_r13_step5_review.png`, `after_r13_profile.png`, `after_r13_legacy_null_sem.png`.

---

## 5. Database & Environment Isolation Confirmation

- **Live Main DB (`D:\Opportunity\backend\opportunity.db`) SHA-256:** `1666E14B3801738A4B16A8C7ADC3FCB8C259F0A60C6291B4FAACFFDC27C1F970` (`88,674,304` bytes) — **unchanged before and after**.
- **Pilot Isolation:** `D:\Opportunity-Pilot` untouched; Pilot backend (`127.0.0.1:8001`, PID `2540`) and frontend (`127.0.0.1:3001`, PID `13016`) remain running undisturbed.
- **Clone Servers:** Temporary clone processes on ports `8000` and `3000` were stopped cleanly after QA verification (`0` active listeners on `8000`/`3000`).
- **Git Branch:** `integration/phase1-phase2-mastery` preserved without commit, reset, clean, push, merge, or rebase.

---

## 6. Remaining / Out-of-Scope Items

- Legacy profiles in `opportunity.db` (`52/52`) retain `current_semester = NULL` and `degree_duration_years = NULL` intentionally until each student explicitly confirms their semester on `/onboarding` (zero silent backfill or live DB write).
- Subsequent Phase 2C items (`R-14`, `R-15`, `R-01`, `R-02`, `R-07`) have **not** been started and await approval.
