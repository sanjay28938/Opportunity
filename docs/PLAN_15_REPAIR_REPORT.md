# Plan 15 Repair Report

**Date:** 2026-12-12
**Workspace:** `D:\Opportunity` only. Pilot untouched.

---

## 1. Changes implemented

| File | Change |
|---|---|
| `frontend/src/app/plan/[id]/page.tsx` | Rebuilt the `#checkpoints` card body to use `checkpointSummary.checkpoints` (authoritative status, last score, passed state) instead of the `next_checkpoint` heuristic. |
| `frontend/src/app/plan/[id]/page.tsx` | Replaced generic "Target Concepts" pills with the phase's real `goal` as **Learning objectives** and the phase's learn/practice steps as **Required preparation**. |
| `frontend/src/app/plan/[id]/page.tsx` | Removed the hardcoded "10 Questions • 15 min"; the card now explains the assessment format and defers question count/duration/supervision to the exam page (authoritative status). |
| `frontend/src/app/plan/[id]/page.tsx` | Added per-card status badge (`passed`/`failed`/`ready`/`locked`), last score, and a **Next** recommended action. |
| `frontend/src/app/plan/[id]/page.tsx` | Locked checkpoints no longer render an exam link; failed checkpoints show "Retake exam", ready shows "Take exam", passed shows "Review result". |
| `frontend/src/app/plan/[id]/page.tsx` | Expanded the section intro to explain what a checkpoint is, why it exists, how results are saved, and that opening the section never marks it complete. |

No backend, API, database, migration or auth code was changed for this repair. No application data was mutated.

## 2. Root causes fixed

- **P1/P2:** `plan.next_checkpoint` was a scheduling hint, not a student status. The page had `checkpointSummary` available but used it only for phase locking in a later section. Now each card reads its own status object.
- **P3:** hardcoded assessment metadata contradicted the backend (`15 min` vs actual `30 min`). Removed.
- **P4/P5:** placeholder `target_concepts` were presented as curriculum concepts; the authoritative phase goal and steps were available in `plan.result_json.roadmap.phases` but unused.

## 3. Not changed (reasons)

- **P6 (32-week plan vs 26-week curriculum):** both are authoritative in different domains (career roadmap vs semester curriculum). Merging them requires a product/data decision and would risk rewriting stable plan IDs — no unapproved DB mutation.
- **P7 (generic `key_topics` in later plan steps, 0 quick checks on roadmap concepts):** content authoring gap, not a code defect. Recorded in the audit.
- **P8 (phase-lock off-by-one risk):** source review only, not triggered by plan 15; changing it without a reproducing case could alter progression behavior.
- CP1 supervision code and admin approval flows were left intact — security controls preserved.

## 4. Verification summary

- Browser: after repair, CP1 shows FAILED, last score 20%, real learning objectives and preparation, and "Retake exam". CP2/CP3 show LOCKED with no exam link and correct next-action text. No console errors.
- `#checkpoints` direct navigation still positions the section at viewport top.
- Opening the section did not change any checkpoint state.
- `npx tsc --noEmit`: exit 0. `npm run build`: exit 0.
- Checkpoint backend tests: 12 passed (isolated DB).

Screenshot after repair: `docs/screenshots/plan15_checkpoints_after.jpeg`. No "before" screenshot was captured; the pre-repair state is documented with accessibility-tree evidence in `PLAN_15_COMPLETE_AUDIT.md` and `PLAN_15_CHECKPOINTS_AUDIT.md`.

## 5. Safety

No Git reset, clean, commit, push or merge. No live DB mutation. Existing modifications and untracked files preserved. Student progress, curriculum records, authorization, and Pilot workspace untouched.
