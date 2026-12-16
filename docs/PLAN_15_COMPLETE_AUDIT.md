# Plan 15 Complete Audit — `/plan/15`

**Date:** 2026-12-12
**Workspace:** `D:\Opportunity` only; Pilot untouched
**Baseline:** branch `integration/phase1-phase2-mastery`, HEAD `af316cf7ece1bf4217fc24c60b8ad7ba0158c0e1`, 27 untracked/modified entries preserved. Main DB `backend\opportunity.db` 93,880,320 B, SHA-256 `42310cd9cd910837015a46e3a696a3620561dc605f10bcf5e3be5dd4b0e550dc`, integrity `ok`, 6 pre-existing `task_hints` FK violations. Pilot DB and ports 8001/3001 were not touched.

---

## 1. How the page was inspected

The live page was opened in the in-app Chromium browser with a real authenticated session. Plan 15 belongs to **user 9 (rana@gmail.com, student)**; viewing it with user 2 correctly returned "Plan Not Found" (ownership enforced). The audit session was switched to user 9 via `/api/auth/session` plus the matching client token, and the page, `#checkpoints` anchor, exam pages and API responses were inspected end-to-end. Source code and DB queries were used to trace data flow.

## 2. What the page is

`/plan/15` is a **Personalized Career Roadmap** generated on Nov 5, 2026:
- Target role: Full Stack Web Developer; Pattern 2 (Foundation Builder Track, diagnostic <50%); beginner level.
- 8 months / 32 weeks, 12 sequential phases, 36 plan steps, 3 project ideas.
- 20-day checkpoint schedule: 12 checkpoints (CP1 day 20 … CP12 day 240).
- Progress checklist: 0 of 36 plan steps completed for this user.

## 3. Problems discovered

| # | Severity | Problem | Evidence |
|---|---|---|---|
| P1 | **HIGH** | Checkpoint cards ignored authoritative status. CP2 was shown as "Next Up / Take Exam" although `GET /plans/15/checkpoints/2/status` returned `can_start:false`, `approval_status:not_requested` and `exam` returned 403. A student could be sent to a locked exam. | Browser + API |
| P2 | **HIGH** | Checkpoint cards showed no real result, score, badge or retry state even though `checkpointSummary` was fetched. CP1 actually has `status=failed`, `last_score=20`. | Browser + `/checkpoints/summary` |
| P3 | **MEDIUM** | Hardcoded "10 Questions • 15 min" on every card. Actual configuration returned by the status endpoint is `total_questions=10`, `time_limit_minutes=30`. | Source + API |
| P4 | **MEDIUM** | "Target Concepts" came from generic plan JSON strings (`Web Development Topic 1`, `Syntax Scaffolding`, `Common Pitfalls & Fixes`) — placeholder text presented as curriculum concepts. The authoritative phase goal (e.g. "Learn semantic markup, document outlines, accessible forms, and browser DevTools.") was available but unused. | DB `plans.result_json` + page source |
| P5 | **MEDIUM** | No required preparation, learning objectives, assessment explanation or next recommended action on checkpoint cards. "View Exam" was used purely from `next_checkpoint`, not status. | Browser |
| P6 | **MEDIUM** | Plan is 32 weeks / 8 months while the semester curriculum DB is 26 weeks / 6 months. The page mixes two structures: plan phases and curriculum weeks. | DB + page |
| P7 | **LOW** | Later roadmap steps use generic `key_topics` such as "Web Development Topic N"; day detail endpoints provide actual roadmap topics but quick-check counts are 0 for those later concepts. | DB + API |
| P8 | **LOW** | Phase locking uses `checkpointSummary` passed set with `pIdx` (off-by-one risk when checkpoint indices are not 1-based) — source review only; not triggered for this plan. | Source |
| P9 | INFO | Unauthenticated or non-owner access is correctly blocked: user 2 received 404 for plan 15. | Browser |

## 4. Data flow verification

Plan record (`plans.id=15`, `user_id=9`, `result_json`) → `/plans/{id}` API → page state. Student profile domain 3 (Full Stack Web Developer) → `/curriculum/weeks` and `/curriculum/days/{w}/{d}`. Checkpoint state → `checkpointApi.getSummary(15)` and `/plans/15/checkpoints/{i}/status`. Assessment results are stored in `checkpoint_attempts` and reported by the backend; the page does not invent them. No hardcoded plan ID was found; `useParams().id` drives all calls.

## 5. Academic quality re-audit

- Beginner foundations: Phase 1–2 are semantic HTML and CSS box model — appropriate for a beginner track.
- Sequencing: phases 1–12 progress HTML → CSS → JavaScript → DOM → async → React → backend → security → capstone; logical.
- Workload: 36 steps × ~6 h = ~216 h over 32 weeks ≈ 6.75 h/week — realistic for a part-time BCA/MCA student.
- Draft leakage: all curriculum week/day rows are published; no draft content is served by the API.
- Later-week activities: day detail for weeks 13 and 26 returns 1 concept and 1 task each — accessible, but thin and with 0 quick checks (content gap, P7).
- Zero-Quick-Check gating: handled by `ConceptReader`'s "mark reviewed" path; no incorrect auto-completion observed.

## 6. Route/anchor verification

`GET /plan/15#checkpoints` positions `#checkpoints` at viewport top (`scrollY=1683`, `getBoundingClientRect().top=0`) without breaking the page. No console or network errors after session established.
