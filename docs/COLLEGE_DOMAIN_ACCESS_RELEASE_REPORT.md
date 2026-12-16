# College Domain Access & Learning Set Release Report

**Scope:** OpportunityAI Main (`D:\Opportunity`)  
**Status:** Server-Side Enforcement & Head Admin UI Complete (Live Activation Pending Migration Approval)  
**Baseline Date:** 2026-12-13  

---

## 1. Objective

Enable Head Admin to control **which domains are enabled** and **which learning sets (`Set 1`..`Set 4`) are unlocked, locked, or scheduled per college**, ensuring that:
- Releases for College A never unlock domains or learning sets for College B.
- Approved students automatically receive access to their assigned college's currently enabled domains and sets without requiring a second approval.
- All checks are enforced server-side across curriculum, diagnostics, onboarding, and learning plans.

---

## 2. Data Model & Week-to-Set Mapping

- **Tables Added ([admission.py](file:///d:/Opportunity/backend/app/models/admission.py)):**
  - `college_domain_access` (`CollegeDomainAccess`): Unique on `(college_id, domain_id)` storing `is_enabled`, `updated_by_user_id`, and `updated_at`.
  - `college_learning_set_releases` (`CollegeLearningSetRelease`): Unique on `(college_id, domain_id, set_number)` storing `status` (`unlocked` | `locked` | `scheduled`), `scheduled_release_at`, `released_by_user_id`, `released_at`, and `updated_at`.
- **Week-to-Set Resolution (`map_week_number_to_set_number` in [admission_service.py](file:///d:/Opportunity/backend/app/services/admission_service.py)):**
  - Resolves week numbers against `curriculum_units` (`set_number = 1..4`) for each domain when available, or deterministic week bucketing across the 26-week curriculum so direct week/day requests cannot bypass set-level locks.
- **Schedule Evaluation (`get_effective_set_status_for_college`):**
  - Scheduled releases remain `scheduled` (locked to students) until `scheduled_release_at <= now(UTC)`, at which point they evaluate as `unlocked`.
  - By default (when no explicit override rows exist), active registry domains default to enabled and `Set 1` is unlocked while `Set 2+` remain locked until explicitly released by Head Admin (unless a student path already unlocked a set historically, preserving legacy progress).

---

## 3. Backend Services & Server-Side Enforcement

### 3.1 Head Admin Management Endpoints ([api/admission.py](file:///d:/Opportunity/backend/app/api/admission.py))
Restricted strictly to `require_head_admin`:
- `GET /admin/colleges/{college_id}/access` — Returns college domains, per-set statuses (`unlocked`, `locked`, `scheduled`), and audit history filtered to admission/domain/set actions.
- `PUT /admin/colleges/{college_id}/domains/{domain_id}` — Enables or disables a domain for the selected college only (`college_domain_enabled` / `college_domain_disabled`).
- `PUT /admin/colleges/{college_id}/domains/{domain_id}/sets/{set_number}` — Sets a specific learning set to `unlocked`, `locked`, or `scheduled` with `scheduled_release_at` (`college_learning_set_unlocked` / `college_learning_set_locked` / `college_learning_set_scheduled`).
- `POST /admin/colleges/{college_id}/domains/{domain_id}/release-next-set` — Atomically unlocks the next locked set (`Set 2` -> `Set 3` -> `Set 4`) for that college and domain.

### 3.2 Student Read & Enforcement Points
- `GET /admission/college-access` ([api/admission.py](file:///d:/Opportunity/backend/app/api/admission.py)): Returns enabled domains and set release states for the authenticated student's verified `college_id`.
- **Direct API Enforcement Across Protected Routes:**
  - [services/profile_service.py](file:///d:/Opportunity/backend/app/services/profile_service.py): Rejects onboarding or domain switch into a domain disabled for the student's college (`HTTP 403`).
  - [api/diagnostic.py](file:///d:/Opportunity/backend/app/api/diagnostic.py): Blocks diagnostic initiation/submission for domains disabled for the student's college (`HTTP 403`).
  - [api/plans.py](file:///d:/Opportunity/backend/app/api/plans.py): Enforces college domain enablement on plan creation and plan domain access (`HTTP 403`).
  - [api/curriculum.py](file:///d:/Opportunity/backend/app/api/curriculum.py) & [services/curriculum_service.py](file:///d:/Opportunity/backend/app/services/curriculum_service.py): Enforces college domain enablement and college set release status on `/curriculum/path`, `/curriculum/sets/{set_number}`, `/curriculum/weeks`, `/curriculum/days/{week_num}/{day_num}`, plus concept, quick-check, task, and reflection endpoints (`HTTP 403` when a domain is disabled or a set is locked for the caller's college).

---

## 4. Frontend Integration

- [CollegeAccessSection.tsx](file:///d:/Opportunity/frontend/src/components/admin/CollegeAccessSection.tsx) embedded inside [admin/page.tsx](file:///d:/Opportunity/frontend/src/app/admin/page.tsx) (**Domain & Set Releases** tab):
  - Select target college.
  - Toggle domain enablement per college (`Enable` / `Disable`).
  - View `Set 1`..`Set 4` badges (`Unlocked`, `Locked`, `Scheduled`) per domain, click **Release Next Set**, lock/unlock individual sets, or schedule future releases with UTC datetime selection.
  - Inspect chronological **Access & Release Audit History** right below the release controls.
- [onboarding/page.tsx](file:///d:/Opportunity/frontend/src/app/onboarding/page.tsx): Fetches `admissionApi.getMyCollegeAccess()` to filter selectable onboarding domains to those enabled for the student's assigned college.
