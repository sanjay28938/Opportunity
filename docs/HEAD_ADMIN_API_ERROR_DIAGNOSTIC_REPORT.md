# Main OpportunityAI — Head Admin API Error Diagnostic Report

**Project:** `D:\Opportunity` (Main OpportunityAI only)  
**Scope:** Strictly read-only root-cause diagnosis; no source files modified, no database writes, no migrations, no service restarts, `D:\Opportunity-Pilot` untouched.  
**Observed Errors:**
1. `GET /api/backend/admin/rankings` -> `500 Internal Server Error`
2. `GET /api/backend/curriculum/path` -> `404 Not Found`

---

## Executive Summary

| Observed Error | Failing Layer | Root Cause | Head Admin Impact | Student / College Admin Impact |
| --- | --- | --- | --- | --- |
| `GET /api/backend/admin/rankings` -> `500` | Backend Service (`ranking_service.py`) | `_compute_student_metrics()` reads nonexistent `dt.percentage_score` on `DiagnosticTest` instead of `DiagnosticTest.percentage` -> `AttributeError`. | **Breaks** `College & Domain Rankings` tab on `/admin` completely whenever any approved student has a completed `DiagnosticTest` (`24` exist in live DB). | **Also breaks College Admin** `GET /api/backend/college-admin/rankings` (`get_college_student_rankings()` calls the same helper) for any college with completed diagnostics. Students unaffected. |
| `GET /api/backend/curriculum/path` -> `404` | Frontend Caller (`my-learning/page.tsx`) + Backend Contract (`curriculum.py`) | Route exists; `my-learning/page.tsx` unconditionally calls `/curriculum/path` for `head_admin`, whose account intentionally has no student `Profile` row (`0` profiles across `24` `head_admin` rows), triggering the backend's `404` no-profile response. | Minor console/network noise **only when visiting `/my-learning`** via the top navbar (`Admin Console` itself never calls `/curriculum/path`; `/my-learning` UI falls back cleanly via `.catch(() => null)`). | Onboarded students (`Profile` present) get `200`. Un-onboarded students lack `Profile` and hit the intentional `404` (`dashboard/page.tsx` redirects to `/onboarding` before reaching line `155`). |

---

## Error 1 — `GET /api/backend/admin/rankings` -> `500 Internal Server Error`

### 1.1 Request Flow & Layer Trace

1. **Frontend Caller:**
   - Rendered when selecting **College & Domain Rankings** in [admin/page.tsx](file:///d:/Opportunity/frontend/src/app/admin/page.tsx#L248) -> [CrossCollegeRankingsSection.tsx](file:///d:/Opportunity/frontend/src/components/admin/CrossCollegeRankingsSection.tsx#L26-L45).
   - Calls `rankingsApi.getHeadAdminRankings(...)` in [api.ts](file:///d:/Opportunity/frontend/src/lib/api.ts#L2327-L2338), sending `GET /api/backend/admin/rankings` (with optional `college_id`, `domain_id`, `search` params when filters/search are set).
   - Browser receives HTTP `500` with plain-text body `"Internal Server Error"`, which `CrossCollegeRankingsSection.tsx` displays in its error `AlertBanner`.
2. **BFF Proxy (`frontend/src/app/api/backend/[...path]/route.ts`):**
   - [route.ts](file:///d:/Opportunity/frontend/src/app/api/backend/%5B...path%5D/route.ts#L86-L283) attaches the server-managed `HttpOnly` Bearer access token and forwards `GET http://127.0.0.1:8000/admin/rankings` cleanly. The BFF simply relays the upstream `500` response.
3. **Backend API Route (`backend/app/api/rankings.py`):**
   - [rankings.py](file:///d:/Opportunity/backend/app/api/rankings.py#L35-L55) defines `@router.get("/admin/rankings", response_model=CrossCollegeRankingsResponse)`.
   - All query parameters (`college_id`, `domain_id`, `search`) default to `None` (optional). Missing filter parameters do **not** cause this error.
4. **Backend Service (`backend/app/services/ranking_service.py`) — Exact Root Cause:**
   - `get_head_admin_rankings()` ([ranking_service.py](file:///d:/Opportunity/backend/app/services/ranking_service.py#L465)) calls `_compute_student_metrics()`.
   - At [ranking_service.py](file:///d:/Opportunity/backend/app/services/ranking_service.py#L162-L175):
     ```python
     for dt in db.execute(diag_stmt).scalars().all():
         if dt.user_id not in diag_by_uid and dt.percentage_score is not None:
             diag_by_uid[dt.user_id] = round(float(dt.percentage_score), 1)
     ```
   - Exact exception from backend logs (`task-1386.log` lines `255–368`, `531–644`, `1679–1792`, `1794–1907`, `1908–2021`, `2098+`):
     ```text
     AttributeError: 'DiagnosticTest' object has no attribute 'percentage_score'
     ```
5. **Model & Live Database Evidence:**
   - In [diagnostic_test.py](file:///d:/Opportunity/backend/app/models/diagnostic_test.py#L47), the `DiagnosticTest` SQLAlchemy model defines **`percentage: Mapped[float]`**, not `percentage_score`.
   - Read-only check against `backend/opportunity.db`: there are **24** completed `DiagnosticTest` rows (`is_completed = 1`) belonging to active, `APPROVED` students (`role = 'student'`).
   - All other SQLAlchemy model fields referenced in `_compute_student_metrics()` (`User`, `College`, `Profile`, `Plan`, `CheckpointAttempt`, `ConceptUnderstandingRecord`, `CurriculumWeek`, `CurriculumDay`, `StudentConceptProgress`, `StudentDayProgress`) and `CrossCollegeRankingsResponse` ([admission.py](file:///d:/Opportunity/backend/app/schemas/admission.py#L202-L208)) match existing model attributes and schema fields cleanly.
   - *(Why tests missed it)*: `test_cui_rankings_methodology_and_college_admin_isolation` in [test_student_admission_and_rankings.py](file:///d:/Opportunity/backend/tests/test_student_admission_and_rankings.py#L441-L582) created `ConceptUnderstandingRecord` and progress rows without inserting any completed `DiagnosticTest` row, so `diag_stmt` returned `[]` and lines `174–175` never executed.

### 1.2 Request Frequency / Loops Check

- **No infinite retry loop:** `CrossCollegeRankingsSection.tsx:26-45` triggers `loadRankings()` once on mount (`activeSection === "rankings"`), once on form submit, and once per change of `selectedCollegeId`, `selectedDomainId`, or `searchInput`. Multiple `500` entries in `task-1386.log` align with separate browser QA tab switches and reloads (lines `255`, `531`, `991`, `1122`, `1679`, `1794`, `1908`, `2098`). *(Minor UX note: putting `searchInput` directly in `useCallback`/`useEffect` dependencies causes an immediate request on every search keystroke without debounce, though not an error loop.)*

### 1.3 Affected Roles & Functional Impact

- **Head Admin:** Cannot view cross-college or student CUI rankings on `/admin?section=rankings`.
- **College Admin:** **Affected identically.** `get_college_student_rankings()` ([ranking_service.py](file:///d:/Opportunity/backend/app/services/ranking_service.py#L382)) for `GET /college-admin/rankings` ([rankings.py](file:///d:/Opportunity/backend/app/api/rankings.py#L12-L32), called by [CollegeStudentRankingsSection.tsx](file:///d:/Opportunity/frontend/src/components/college/CollegeStudentRankingsSection.tsx#L29)) calls the same `_compute_student_metrics()` helper and fails with the same `AttributeError` whenever that college has an approved student with a completed `DiagnosticTest`.
- **Students:** Unaffected (no access to admin or college ranking endpoints).

### 1.4 Safest Proposed Correction

1. In [ranking_service.py](file:///d:/Opportunity/backend/app/services/ranking_service.py#L174-L175), change `dt.percentage_score` to **`dt.percentage`**:
   ```python
   for dt in db.execute(diag_stmt).scalars().all():
       if dt.user_id not in diag_by_uid and dt.percentage is not None:
           diag_by_uid[dt.user_id] = round(float(dt.percentage), 1)
   ```
   *(Does not alter CUI weights, evidence tiers, student scores, or ranking formulas — simply reads the actual `DiagnosticTest.percentage` column already defined on the model.)*
2. Add a regression test case in [test_student_admission_and_rankings.py](file:///d:/Opportunity/backend/tests/test_student_admission_and_rankings.py) inserting at least one completed `DiagnosticTest` row with `percentage` populated and asserting `200 OK` plus `diagnostic_score` population for both `GET /admin/rankings` and `GET /college-admin/rankings`.
3. *(Optional minor frontend improvement)* Debounce `searchInput` in `CrossCollegeRankingsSection.tsx` (or trigger search explicitly on submit/debounced timer) so typing does not fire unthrottled requests per character.

---

## Error 2 — `GET /api/backend/curriculum/path` -> `404 Not Found`

### 2.1 Request Flow & Layer Trace

1. **Frontend Callers:**
   - Complete search across `frontend/src` confirms only **two** places call `curriculumApi.getStudentPath()` ([api.ts](file:///d:/Opportunity/frontend/src/lib/api.ts#L1037-L1039)):
     1. [my-learning/page.tsx](file:///d:/Opportunity/frontend/src/app/my-learning/page.tsx#L151): `enforceRoleAccess(router, ["student", "head_admin"])` explicitly permits `head_admin`, and `My Learning` appears in the `head_admin` top navbar ([Navbar.tsx](file:///d:/Opportunity/frontend/src/components/Navbar.tsx#L114)). On mount, `reload()` unconditionally invokes `curriculumApi.getStudentPath().catch(() => null)`.
     2. [dashboard/page.tsx](file:///d:/Opportunity/frontend/src/app/dashboard/page.tsx#L155): Student-only (`enforceRoleAccess(router, ["student"])`); redirects to `/onboarding` at line `88-90` if `userProfile` is missing or incomplete, so `head_admin` does not trigger this caller.
   - **Important:** `/admin` and `/admin/*` pages do **not** call `/curriculum/path`; `task-1386.log` lines `515` and `2025` confirm `GET /curriculum/path -> 404` fired specifically alongside `/curriculum/today` (`200`), `/curriculum/weeks` (`200`), and `/curriculum/understanding/review/due` (`200`) during `/my-learning` page loads.
2. **BFF Proxy (`frontend/src/app/api/backend/[...path]/route.ts`):**
   - Forwards `GET /api/backend/curriculum/path` cleanly to `GET http://127.0.0.1:8000/curriculum/path` and relays upstream `404`.
3. **Backend API Route & Service (`curriculum.py` + `curriculum_service.py`) — Exact Cause:**
   - **The route was NOT renamed or removed.** It exists at `@router.get("/path", response_model=StudentPathResponse)` in [curriculum.py](file:///d:/Opportunity/backend/app/api/curriculum.py#L135-L158) (router `prefix="/curriculum"` at line `41`).
   - At [curriculum.py](file:///d:/Opportunity/backend/app/api/curriculum.py#L149-L157), `get_student_curriculum_path()` calls `curriculum_service.get_student_path_summary(db=db, user_id=current_user.id)`.
   - In [curriculum_service.py](file:///d:/Opportunity/backend/app/services/curriculum_service.py#L2180-L2185), `get_student_path_summary()` queries `Profile` (`profiles` table) for `user_id`; when `profile is None`, it returns `None`.
   - `curriculum.py:153-157` then intentionally raises:
     `HTTP 404 Not Found` — `{"detail": "Student curriculum path not found. Please complete profile onboarding."}`
   - Read-only check against `backend/opportunity.db`: **0 of 24** `head_admin` accounts have a row in `profiles` (`head_admin_profiles: []`), because `Profile` is a student onboarding record.
   - Note also why sibling endpoints on `/my-learning` succeeded (`200 OK`) for `head_admin` while `/curriculum/path` returned `404`:
     - `GET /curriculum/weeks` ([curriculum.py](file:///d:/Opportunity/backend/app/api/curriculum.py#L239-L245)) explicitly falls back to `target_domain_id = 2` when `profile` is absent.
     - `GET /curriculum/today` ([curriculum.py](file:///d:/Opportunity/backend/app/api/curriculum.py#L615-L622)) returns a default summary without requiring a `Profile` row.
   - Furthermore, [test_curriculum_path_security_and_isolation](file:///d:/Opportunity/backend/tests/test_multi_semester_onboarding_phase2.py#L268-L281) explicitly asserts `res_no_profile.status_code == 404` when a student without a `Profile` requests `GET /curriculum/path`. Changing backend `404` to `200` unconditionally would break that existing backend contract test.

### 2.2 Request Frequency / Loops Check

- **No retry loop:** `my-learning/page.tsx:179-183` invokes `reload()` once on mount (`[router]` dependency) and swallows the `404` via `.catch(() => null)`, resulting in exactly one `GET /curriculum/path -> 404` per visit to `/my-learning`.

### 2.3 Affected Roles & Functional Impact

- **Head Admin (`admin` console `/admin`, `/admin/*`):** **Unaffected.** `/admin` does not call `/curriculum/path`.
- **Head Admin (`My Learning` `/my-learning`):** UI still renders weeks/concepts (`path` stays `null` via `.catch(() => null)` and falls back to `"Program · Selected domain"` at [my-learning/page.tsx](file:///d:/Opportunity/frontend/src/app/my-learning/page.tsx#L280)), **but** every `/my-learning` load logs a failing `404 Not Found` request in DevTools Console & Network.
- **College Admin:** Unaffected (no access to `/my-learning` or `/curriculum/path`).
- **Students:** Onboarded students with a `Profile` receive `200 OK`. Students without a `Profile` receive the intended `404` if calling `/curriculum/path` directly.

### 2.4 Safest Proposed Correction

- **Frontend Role Guard in `my-learning/page.tsx` (Primary, zero backend contract breakage):**
  - In [my-learning/page.tsx](file:///d:/Opportunity/frontend/src/app/my-learning/page.tsx#L146-L157), read `getUser()` (already imported/available in `lib/auth.ts`). Only call `curriculumApi.getStudentPath()` when `user?.role === "student"`; for `head_admin`, resolve `pathData = null` cleanly without issuing an HTTP request that expects a student onboarding `Profile`.
  - This eliminates browser console/network `404` errors when Head Admin visits `My Learning` while keeping backend `GET /curriculum/path` 100% compliant with `test_curriculum_path_security_and_isolation` (`assert res_no_profile.status_code == 404`).

---

## Approval Request (Phase 3 Gate)

No files have been modified in this diagnostic step. Please confirm approval to apply the two minimal fixes:

1. **Backend (`backend/app/services/ranking_service.py` + regression test in `backend/tests/test_student_admission_and_rankings.py`):**
   - Replace `dt.percentage_score` with `dt.percentage` at lines `174–175` and add a completed `DiagnosticTest` regression assertion covering both `/admin/rankings` and `/college-admin/rankings`.
2. **Frontend (`frontend/src/app/my-learning/page.tsx`):**
   - Guard `curriculumApi.getStudentPath()` on `user?.role === "student"` so `head_admin` browsing `/my-learning` does not trigger an avoidable `404`.
