# Student Performance & CUI Rankings Report

**Scope:** OpportunityAI Main (`D:\Opportunity`)  
**Status:** Backend CUI Ranking Engine, Role-Isolated APIs, and Integrated Admin/College UI Complete  
**Baseline Date:** 2026-12-13  

---

## 1. Core Principle: Understanding Over Content Completion

OpportunityAI ranks approved students strictly on **demonstrated understanding** rather than lesson completion counts or superficial activity. Rather than introducing a competing scoring model, [ranking_service.py](file:///d:/Opportunity/backend/app/services/ranking_service.py) directly reuses the authoritative Composite Understanding Index (CUI) model (`ConceptUnderstandingRecord`) and weights from [understanding_service.py](file:///d:/Opportunity/backend/app/services/understanding_service.py):

- **Transfer Problem Solving (`WEIGHT_TRANSFER`):** `0.35` (35%)
- **Fault Localization & Debugging (`WEIGHT_DEBUG`):** `0.25` (25%)
- **Predictive Code Tracing (`WEIGHT_PREDICTION`):** `0.20` (20%)
- **Spaced Retention Verification (`WEIGHT_RETENTION`):** `0.20` (20%)

---

## 2. Evidence Tiering, Missing Data Honesty & Tie Handling

Implemented in `_compute_student_metrics()` and `_sort_and_assign_ranks()` in [ranking_service.py](file:///d:/Opportunity/backend/app/services/ranking_service.py):

1. **Three Explicit Evidence Tiers (in strict descending sort order):**
   - `ESTABLISHED` — Verified CUI records with spaced retention / verified mastery evidence.
   - `PROVISIONAL` — CUI evaluation evidence present, but spaced retention mastery has not yet been established.
   - `INSUFFICIENT_EVIDENCE` — Zero evaluated CUI records (`avg_cui = None`). Regardless of how many curriculum lessons or videos a student clicked through (`progress_percentage`), `INSUFFICIENT_EVIDENCE` always ranks below `PROVISIONAL` and `ESTABLISHED`, and missing scores are returned as `null` rather than fabricated.
2. **Sort & Competition Tie-Breaking (`_primary_tie_key`, `_sort_and_assign_ranks`):**
   - Ordered by: Evidence Tier (`ESTABLISHED > PROVISIONAL > INSUFFICIENT_EVIDENCE`), Average CUI descending, Verified Mastered concepts descending, Evaluated concepts count descending, Checkpoint average score descending, Diagnostic score descending, Curriculum progress percentage descending, and deterministic `user_id` tie-breaker.
   - Exact ties on `(evidence_status, avg_cui, verified_mastered_count, evaluated_concepts_count)` receive identical competition `rank` (`1, 1, 3`) and `is_tied = true`.
3. **Methodology Transparency:** Every ranking response includes `methodology` containing exact weights, provisional policy text, and tie-breaking documentation.

---

## 3. Role-Scoped APIs & Tenant Isolation

Implemented in [api/rankings.py](file:///d:/Opportunity/backend/app/api/rankings.py) and registered in [main.py](file:///d:/Opportunity/backend/app/main.py):

- **`GET /college-admin/rankings`** (`require_college_admin`):
  - Derives `target_college_id` strictly from `actor_user.college_id` on the server.
  - Explicitly rejects (`HTTP 403`) any request passing a `college_id` query parameter differing from `actor_user.college_id`.
  - Supports `domain_id` filter (`None` = overall across domains) and `search` (student name or university registration number).
  - Logs `college_rankings_viewed` via `audit_service.log_event()`.
- **`GET /admin/rankings`** (`require_head_admin`):
  - Authorized cross-college visibility supporting optional `college_id`, `domain_id`, and `search` filters.
  - Returns both per-college CUI comparison aggregates (`college_comparisons`) and individual student rankings (`rankings`).
  - Logs `head_admin_rankings_viewed` via `audit_service.log_event()`.

---

## 4. UI Integration (Bright-Only Dashboards)

- **College Admin Dashboard ([college/dashboard/page.tsx](file:///d:/Opportunity/frontend/src/app/college/dashboard/page.tsx)):**
  - Embedded [CollegeStudentRankingsSection.tsx](file:///d:/Opportunity/frontend/src/components/college/CollegeStudentRankingsSection.tsx) displaying campus-scoped student rankings, domain filter (`All Domains (Overall)` or individual domain), search input, CUI component columns, progress %, evidence status badges (`ESTABLISHED`, `PROVISIONAL`, `INSUFFICIENT_EVIDENCE`), tie indicators, and explicit CUI weight methodology callout.
- **Head Admin Dashboard ([admin/page.tsx](file:///d:/Opportunity/frontend/src/app/admin/page.tsx)):**
  - Integrated [CrossCollegeRankingsSection.tsx](file:///d:/Opportunity/frontend/src/components/admin/CrossCollegeRankingsSection.tsx) under the **Cross-College Rankings** tab with college selector, domain selector, institution comparison cards, and searchable student rankings table.
- All UI additions follow `DESIGN_SYSTEM.md`: bright surfaces (`#ffffff` / `#f8fafc`), Lucide icons only, zero emojis, zero raw Unicode arrows, zero native browser dialogs, loading/empty/error states, and zero unnecessary personal fields exposed.
