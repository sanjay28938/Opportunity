# Plan 15 Checkpoints Audit — `#checkpoints`

**Date:** 2026-12-12
**Companion:** `PLAN_15_COMPLETE_AUDIT.md`

---

## 1. What a checkpoint is (verified from backend and UI)

A checkpoint is a **sealed 20-day milestone exam** for one roadmap phase. It verifies mastery of that phase before the next phase unlocks. Questions are not sent to the browser until the server confirms the student may start (`can_start`), preventing question leakage. Results are stored server-side in `checkpoint_attempts` and surfaced through `/plans/{id}/checkpoints/{index}/status` and `/summary`.

## 2. Workflow traced

| Question | Answer from implementation |
|---|---|
| Why needed? | Gate progression to the next phase; measure mastery of the phase's objectives. |
| When appears? | Every 20 calendar days per `plan.checkpoint_schedule` (CP1 day 20 … CP12 day 240). |
| Objectives assessed? | `roadmap.phases[i].goal` (e.g. "Learn semantic markup, document outlines, accessible forms, and browser DevTools."). Previously the UI showed generic `target_concepts` instead. |
| Topics/prerequisites? | `phase.steps` (`... Step-by-Step Concepts`, `... Hands-on Practice`, `... Review & Checkpoint Prep`) are the preparation. Earlier checkpoints must be passed to unlock later phases. |
| How completed? | Open `/plan/15/checkpoint/{i}`, satisfy lock/approval/supervision rules, answer the sealed exam, submit. |
| How calculated? | Server grades answers; `CheckpointResultResponse` includes `score`, `total_questions`, `percentage`, `passed`, `weak_concepts`, `badge_unlocked`, `remediation_advice`, `completed_at`. Pass threshold is administrator-controlled. |
| How saved? | `checkpoint_attempts` rows; summary reflects `status`, `last_score`, `passed_at`, `badge`. |
| After passing? | Next phase unlocks; badge may be awarded; next action is to continue the roadmap. |
| After failing? | `status=failed`, weak concepts and remediation advice returned; exam can be retaken after review. |
| Retry? | Yes — verified by CP1 (`status=failed`, `last_score=20`) showing "Retake exam". |
| Effect on future learning? | Later phases remain locked until required checkpoints pass. |

## 3. Live state at audit time

| Checkpoint | Authoritative status | UI before repair | UI after repair |
|---|---|---|---|
| CP1 (day 20) | `failed`, last score 20% | generic card, no result, "View Exam" | FAILED badge, last score, preparation, "Retake exam" |
| CP2 (day 40) | `locked`, `approval_status=not_requested`, exam 403 | "Next Up / Take Exam" | LOCKED badge, no exam link, next-action guidance |
| CP3–CP12 | `locked` | "View Exam" | LOCKED badge, no exam link |

`GET /plans/15/checkpoints/2/status` returns `can_start:false`, `time_limit_minutes:30`, `total_questions:10`, `reason_locked:"Milestone Exam #2 has not been approved by Head Administration yet."` The exam detail page correctly shows "Milestone Checkpoint #2 Locked — Awaiting Head Admin Approval" with zero question leakage.

## 4. Direct `#checkpoints` navigation

`GET /plan/15#checkpoints` → section exists, `scrollY=1683`, `checkpoints.getBoundingClientRect().top=0`. Opening the section does **not** change any checkpoint state (verified: statuses unchanged after navigation).

## 5. Backend assessment verification

`tests/test_milestone_exam_governance.py` and `tests/test_phase5_modules.py`: **12 passed**, covering:
- Head-admin exam CRUD and duration configuration
- College-admin approval request and head-admin approve/reject
- Scheduling
- Student lockout and unlock flow
- Custom exam questions and duration served to students
- Exam generation and grading
- Failing result with weak concepts and remediation
- Checkpoint summary progression

These tests use the isolated in-memory test database; no live student progress was modified.

## 6. Remaining checkpoint gaps

1. The plan's `target_concepts` remain generic strings in `plans.result_json`; they are no longer displayed as if authoritative, but the data itself was not rewritten (no DB mutation without approval).
2. CP1 requires a supervised 6-character session code, so a real live exam submission could not be performed without proctor credentials. Grading/persistence were verified via isolated backend tests instead.
3. Question count and duration are no longer claimed on the card; they appear only on the exam page from authoritative status.
