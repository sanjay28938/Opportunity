# Plan 15 Browser Verification

**Date:** 2026-12-12
**Session:** user 9 (rana@gmail.com, student), owner of plan 15 — authenticated via `/api/auth/session` with matching client token.

---

## 1. Page walkthrough

| Check | Result |
|---|---|
| Unauthenticated / non-owner | User 2 opening `/plan/15` sees "Plan Not Found" and two `/plans/15` 404s — ownership enforced. |
| Owner page | 200, 19,979 chars of rendered content, no console/network errors. |
| Header | "Personalized Career Roadmap", generated Nov 5 2026, Curated Curriculum · Pattern 2 (Foundation Builder Track), STANDARD TRACK. |
| Plan chips | FULL STACK WEB DEVELOPER, PATTERN 2 · FOUNDATION BUILDER (<50%), 8 MONTHS TRACK, BEGINNER TRACK. |
| Progress | 0% overall; 0 of 36 steps completed (authoritative plan steps). |
| Sections | Target Role Fit Analysis, Technical Skill Gaps & Strengths, Pattern 2 explanation, roadmap phases, projects, 20-Day Assessment Checkpoints, phase matrix. |
| Launchpad links | Full Domain Syllabus, Campus Problem Hub, 20-Day Checkpoints, Portfolio & Resume Builder — all render. |
| Loading/empty/error | Not triggered for owner; non-owner error state verified. |

## 2. Checkpoints section

| Check | Result |
|---|---|
| `#checkpoints` direct URL | section exists, `scrollY=1683`, section top = 0, page still functional. |
| Anchor link "20-Day Checkpoints" | present in header launchpad. |
| CP1 after repair | FAILED badge; date Nov 25 2026; real objective "Learn semantic markup, document outlines, accessible forms, and browser DevTools."; required preparation (Step-by-Step Concepts, Hands-on Practice); assessment-format explanation; "Last score: 20% · Not passed"; Next: "Review the phase topics and retake this assessment."; link "Retake exam". |
| CP2 after repair | LOCKED badge; real CSS objective and preparation; Next: "Complete earlier checkpoints and wait for administrator approval."; **no exam link**. |
| CP3–CP12 after repair | LOCKED badges, no exam links. |
| State persistence | Opening the section and navigating to `#checkpoints` did not change statuses or scores (verified against `/summary` before/after). |
| No fabricated results | Cards show only values returned by `/checkpoints/summary`; no invented scores/completions. |

## 3. Exam pages

- `/plan/15/checkpoint/2` renders "Milestone Checkpoint #2 Locked — Awaiting Head Admin Approval", shows 30-minute duration, 10 questions, open-window mode, scheduled session time, and the integrity/zero-leakage notice. No questions are sent while locked. No console errors.
- `/plan/15/checkpoint/1` is `can_start:true` but `mode:"supervised"`; the exam API requires a 6-character proctor session code. A live submission was therefore not performed without credentials. Grading/persistence were verified via 12 isolated backend tests.

## 4. Automated checks

| Check | Result |
|---|---|
| `npx tsc --noEmit` | exit 0 |
| `npm run build` | exit 0 |
| Checkpoint backend tests (`test_milestone_exam_governance.py`, `test_phase5_modules.py`) | 12 passed, 1 warning |
| Frontend Node security tests (earlier session) | 14 passed |

## 5. Screenshots

- After repair (checkpoints section): `docs/screenshots/plan15_checkpoints_after.jpeg`
- Before state: no screenshot was captured; pre-repair behavior is recorded as accessibility-tree evidence in the two audit reports.

## 6. Responsive/desktop/tablet/mobile

Layout uses `grid-cols-1 sm:grid-cols-2 lg:grid-cols-3` for checkpoint cards and responsive flex wrapping elsewhere. Browser verification was performed at the available desktop viewport; explicit tablet/mobile viewport emulation was not available in this tool session — recorded as a verification gap rather than claimed as tested.

## 7. Remaining issues

1. Generic `target_concepts` strings remain in the plan's stored JSON (not displayed as authoritative after repair); changing them requires an approved DB mutation.
2. 32-week plan vs 26-week curriculum mismatch remains by design.
3. Later roadmap steps have 0 quick checks and generic `key_topics` — academic content gap.
4. CP1 live exam could not be completed without a proctor session code.
