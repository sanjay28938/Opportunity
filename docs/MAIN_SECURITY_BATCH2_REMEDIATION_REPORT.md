# OpportunityAI Main — Security Batch 2: SEC-002 (CUI and Mastery Integrity) Remediation Report

**Scope:** OpportunityAI Main (`D:\Opportunity`)  
**Finding Remediated:** `SEC-002` ONLY (from `MAIN_SECURITY_AUDIT_REPORT.md`)  
**Date:** 2026-12-08  
**Branch / HEAD:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70`  

---

## 1. Executive Summary

`SEC-002` has been remediated across both the backend understanding/adaptive engines and the frontend curriculum components so students can no longer submit arbitrary `score`, `passed=true`, or mastery claims to falsify `ConceptUnderstandingRecord`, `UnderstandingAttemptHistory`, `SpacedReviewItem`, or `TopicMasteryEvidence`.

- Client-submitted raw scores on `POST /curriculum/understanding/evidence`, `POST /curriculum/understanding/review/{review_id}/submit` (legacy unverified branch), `POST /api/adaptive/spaced-reviews/{review_id}/submit`, and student-initiated `POST /api/adaptive/spaced-reviews/schedule` are now strictly rejected (`HTTP 403` / `HTTP 400`).
- CUI evidence is now persisted exclusively from server-side assessment engines (`curriculum_service.grade_task_code_submission`, `project_service.emit_project_cui_evidence_server_derived`, and `understanding_service.submit_spaced_review` with HMAC-signed `challenge_token` and server-graded `QuickCheckQuestion` answers).
- Existing CUI weights (`Transfer: 0.35`, `Debug: 0.25`, `Prediction: 0.20`, `Retention: 0.20`), missing-evidence rules (`None` preservation, no synthetic scores), and historical student records in `opportunity.db` were preserved untouched.

---

## 2. Source Changes

### Backend
- **`D:\Opportunity\backend\app\api\understanding.py`**
  - `submit_understanding_evidence` (`POST /curriculum/understanding/evidence`): Continues verifying published concept accessibility via `_ensure_student_concept_published(..., require_db_row=True)` (`404` for nonexistent/draft concepts), then rejects direct client-submitted evidence (`score` / `passed`) with `HTTP 403 Forbidden`.
  - `submit_spaced_review_endpoint` (`POST /curriculum/understanding/review/{review_id}/submit` & `/reviews/{review_id}/submit`): Stopped forwarding client `payload.score` to `submit_spaced_review` and removed `payload.score` fallback in `SpacedReviewSubmitResponse`.
- **`D:\Opportunity\backend\app\services\understanding_service.py`**
  - `record_understanding_evidence`: Replaced the blacklist check (`!= "legacy_progression_only"`) with a strict whitelist check requiring `feedback_details["evaluation_mode"] == "objective_server_graded"` before any `attempt_type == "retention"` history or score update can be written (`ValueError` otherwise). Preserved `0.35 / 0.25 / 0.20 / 0.20` CUI weighting, missing-evidence `None` semantics, and spaced review scheduling strictly upon server-validated `PROVISIONAL_COMPETENT` or `VERIFIED_MASTERED` status.
  - `submit_spaced_review`: Removed the `legacy_progression_only` fallback path that previously accepted a bare client `score` to complete `SpacedReviewItem`, log retention attempts, and advance repetition intervals. Now unconditionally requires a valid HMAC `challenge_token` and server-graded `answers` against `QuickCheckQuestion` records.
- **`D:\Opportunity\backend\app\api\adaptive.py`**
  - `schedule_spaced_review` (`POST /api/adaptive/spaced-reviews/schedule`): Restricted to `head_admin` and matching-college `college_admin`, blocking students (`HTTP 403 Forbidden`) from manually seeding or advancing `SpacedReviewItem` records with client-chosen `recall_score` values.
  - `submit_spaced_review` (`POST /api/adaptive/spaced-reviews/{review_id}/submit`): Disabled unverified student/client `recall_score` submission with `HTTP 403 Forbidden`, directing callers to `/curriculum/understanding/review/{review_id}/challenge` and `/submit`.

### Frontend
- **`D:\Opportunity\frontend\src\components\curriculum\TaskCard.tsx`**
  - Removed the redundant client-side `curriculumApi.submitUnderstandingEvidence(...)` call and unused `lastSubmittedEvidenceSignature` state from `handleGradeTask`. Server-side `curriculumApi.gradeTask` (`grade_task_code_submission`) already records verified `transfer`, `debug`, and `prediction` evidence with hint penalties and disqualification rules intact.
- **`D:\Opportunity\frontend\src\components\curriculum\ConceptReader.tsx`**
  - Removed the unverified client-side `curriculumApi.submitUnderstandingEvidence({ attempt_type: "prediction", ... })` call from `handleGradeQuestion`, preserving quick-check isolation from CUI `prediction_score` and avoiding `403` console warnings. `UnderstandingPulse.tsx` was inspected and confirmed to only call `/curriculum/understanding/feedback` (micro-pulse feedback and beginner tier step-down; does not touch CUI or mastery).

### Tests Updated / Added
- **Added `D:\Opportunity\backend\tests\test_security_batch2_sec002.py`** (`4` test functions in isolated `:memory:` SQLite with `StaticPool`).
- **Updated `D:\Opportunity\backend\tests\test_understanding_engine_phase2.py`**:
  - Migrated `test_evidence_persistence_and_attempt_history` and the 3 spaced-review integration tests from legacy raw client-score payloads to SEC-002 server-graded tasks and HMAC `challenge_token` + `answers` submissions, and aligned domain IDs (`domain_id=2`) with `domain_registry` publish policy (`domain_id=5` is FDE authoring-locked).
- **Updated `D:\Opportunity\backend\tests\test_zero_paid_ai_compliance.py`**:
  - Seeded an approved `RecruitmentShortlist` + `ShortlistCandidate` for `generate_jd_tailored_resume` in line with Batch 1A (`verify_student_shortlist_access`).

---

## 3. Before vs. After Behavior

| Vector / Path | Before (`SEC-002`) | After Remediation |
|---|---|---|
| `POST /curriculum/understanding/evidence` with forged `score=1.0`, `passed=true` | Accepted verbatim; wrote `UnderstandingAttemptHistory`, updated `ConceptUnderstandingRecord`, computed `cui=1.0`, granted `VERIFIED_MASTERED`, and created `SpacedReviewItem` | Returns `HTTP 403 Forbidden` (after draft-concept `404` gate); `0` records written, CUI stays `None` / `NOT_STARTED` |
| `POST /curriculum/understanding/review/{id}/submit` with bare `{"score": 0.95}` | Legacy branch marked review `COMPLETED`, wrote `retention` history row, and extended intervals (`3 -> 7 -> 14 -> 30` days) without challenge verification | Rejected with `HTTP 400 Bad Request` requiring `challenge_token` and objective `answers`; `SpacedReviewItem` stays pending |
| `POST /api/adaptive/spaced-reviews/{id}/submit` or `.../schedule` as student | Accepted raw `recall_score` from student client to create/advance `SpacedReviewItem` | Rejected with `HTTP 403 Forbidden`; students can trigger spaced reviews only via server-validated mastery and complete them only via signed challenges |
| `TaskCard.tsx` after hint-penalized/disqualified code task | Sent unpenalized client `res.score` to `/evidence`, overriding server hint deductions (`0.90` / disqualification at hint >= 3) | Does not call `/evidence`; relies strictly on authoritative server `grade_task_code_submission` evidence |
| `ConceptReader.tsx` quick-check completion | Sent client-computed ratio as `prediction` evidence via `/evidence` | Calls `gradeQuickCheck` + `completeConcept` only; `quick_check` remains isolated from CUI `prediction` |

---

## 4. Isolated Regression & Verification Results

### Pytest Suite (`12` test files — `98 passed, 0 failed, 0 skipped`)
Executed `.\.venv\Scripts\python.exe -m pytest -vv -rs ...` against isolated in-memory / `tmp_path` databases:

| Suite | Passed | Coverage Summary |
|---|---|---|
| `tests/test_security_batch2_sec002.py` | **4** | Forged `score=1.0`/`passed=true` & direct mastery rejection; cross-student review/project theft (`403`/`404`), tampered tokens, raw score rejection & duplicate review/ledger blocking (`400`/ledger dedup); genuine server-graded 4-vector `VERIFIED_MASTERED` + exact `0.35/0.25/0.20/0.20` CUI + incomplete-evidence gate; unsuccessful prediction/recall failure (`STRUGGLING`, `1`-day reset, no premature spaced revision) |
| `tests/test_understanding_engine_phase2.py` | **20** | CUI missing/incomplete/threshold rules, AST misconception detection, server-graded mastery lifecycle, pedagogy tiers, canonical aliases, challenge-verified spaced review lifecycle, ownership & duplicate checks |
| `tests/test_security_batch1.py` | **6** | Batch 1 `SEC-001`, `SEC-003`..`SEC-007` RBAC & scoping (including `/api/adaptive/spaced-reviews/schedule` by `head_admin`) |
| `tests/test_security_batch1a.py` | **5** | Student recruitment IDOR, `head_admin`-only HR approvals, idea report target consistency, talent & project milestone HTTP checks |
| `tests/test_phase3a_integrity.py` | **26** | Challenge tokens, Java Docker sandbox, AST anti-cheat validation, infrastructure failure protection |
| `tests/test_multi_vector_tasks.py` | **7** | Transfer hint gates (<=1 full, 2 damped `0.90`, >=3 denied), debug bridge, predict bridge, CUI formula |
| `tests/test_quick_check_concurrency.py` | **8** | Serialized quick checks, distinct question scoring, strict isolation from CUI `prediction` |
| `tests/test_confidence_calibration.py` | **4** | Single & longitudinal CCI, isolation from CUI, infra-failure protection |
| `tests/test_adaptive_learning_phase3e.py` | **7** | Retention decay, tier adjustments, prerequisite diagnosis, remediation queue, learning path |
| `tests/test_project_cui_bridge.py` | **4** | Milestone CUI emission, fault-repair reproduction/repair gate, version mismatch rejection |
| `tests/test_r14_batch_a_safety.py` | **4** | Draft leakage blocking (including `/curriculum/understanding/evidence` returning `404` on draft concepts), zero-QC completion, spreadsheet non-execution |
| `tests/test_zero_paid_ai_compliance.py` | **3** | Offline `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False`, `UnderstandingPulse` 5 feedback choices |

*(Note: total test count reported by pytest collection is `98 passed, 1 warning in 97.27s`, zero failed, zero skipped.)*

### Frontend TypeScript Check
- Ran `npx tsc --noEmit` in `D:\Opportunity\frontend`: **exit code `0`** (zero errors).

---

## 5. Unresolved Risks & Scope Boundaries

- **Remaining Security Backlog (`SEC-008` through `SEC-016`):** Intentionally untouched per explicit Batch 2 scope (`SEC-002` only). Notably, `SEC-008` (`project_runner_service.py` container stub) and `SEC-011` (`code_runner_service.py` JS validation) remain pending future approved batches and affect how capstone/JS grading executes once container sandboxing is remediated.
- **Unmodified Live Legacy Records:** Existing `ConceptUnderstandingRecord` / `UnderstandingAttemptHistory` rows in `opportunity.db` were intentionally left untouched in accordance with the no-live-DB-mutation boundary. If untrusted test/historical evidence predating this patch exists in a production database, a separate offline audit/recomputation migration would be required once approved.
- **Next Gate:** SEC-002 remediation is complete; awaiting explicit user approval before proceeding to any remaining security findings.

---

## 6. Database, Git & Pilot Isolation Verification

- **Main Live Database (`D:\Opportunity\backend\opportunity.db`):**
  - Size: `88,674,304` bytes (unchanged)
  - SHA-256: `248B8042093C4B5C97FBE9EB2B3665490042C09BBF4185BBEE3F7AC5628FB8F1` (identical to baseline)
  - `PRAGMA integrity_check`: `('ok',)`
- **Git State:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (uncommitted modifications preserved, no reset/clean/commit/push)
- **Pilot Environment & Ports:** Untouched (`127.0.0.1` ports `8000=True, 3000=True, 8001=True, 3001=True`)
