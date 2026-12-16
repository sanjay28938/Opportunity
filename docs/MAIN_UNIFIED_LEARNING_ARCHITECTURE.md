# Main Unified Learning — Phase 2 Architecture

**Date:** 2026-12-12
**Companion:** `MAIN_UNIFIED_LEARNING_AUDIT.md`

---

## 1. Single destination

`GET /my-learning` — one student-facing route, with optional query parameters for deep links:

| Param | Meaning | Example |
|---|---|---|
| `view` | active section: `overview` (default), `today`, `week`, `day`, `syllabus` | `?view=week` |
| `week` | week_number 1–26 | `&week=7` |
| `day` | day_number 1–7 | `&day=3` |
| `plan` | legacy plan id (context only; domain comes from path) | `&plan=15` |

Navbar shows one primary item, **My Learning**, for students (and head admins where applicable), replacing the separate Today and Curriculum items.

## 2. Component hierarchy

```
MyLearningPage (client)
├── LearningHeader            // domain, semester, progress, current week/month, targets
├── TabBar                    // Overview | Today | Weekly Plan | Full Syllabus
├── OverviewPanel
│   ├── ProgressSummary       // completed days, concepts, understanding
│   ├── SpacedReviewQueueCard // reused, unchanged
│   └── TodaySnapshot         // today's topic + continue action
├── TodayPanel
│   ├── TodayHero             // from GET /curriculum/today (sync side-effect preserved)
│   ├── ConceptList           // study buttons → ConceptReader
│   ├── FlattenedQuickChecks  // gradeQuickCheck across concepts
│   ├── TaskCards             // TaskCard with isUnlocked=true (today semantics)
│   └── ReflectionForm        // submitReflection → day completion
├── WeeklyPlanPanel
│   ├── WeekStrip             // 26 week buttons, status badges
│   ├── WeekDetail            // 7 day cards, lock state, counts
│   └── DayDetail             // prepare checklist, recap, concept list,
│                             // gated TaskCards, reflection, UnderstandingPulse
├── SyllabusPanel
│   ├── MonthPhaseTabs        // 6 phases
│   ├── WeekMatrix            // 26 weeks × topics/objectives/prereqs/status
│   └── PrintButton           // window.print()
└── ConceptReader (modal)     // reused from components/curriculum
    └── VisualizerHost / WorkingExampleHost / UnderstandingPulse
```

## 3. Data flow — one authoritative source

All reads/writes go through the existing `curriculumApi` in `frontend/src/lib/api.ts` and the existing `/curriculum*` backend endpoints. No new endpoint, no new table, no duplicated generation logic.

- Domain: `GET /curriculum/path` (`domain_id`) with backend profile fallback; `plan` query is display/compat only — no `target_role` heuristic duplicate.
- Weeks: `GET /curriculum/weeks` (optionally `?domain_id=` from path).
- Day: `GET /curriculum/days/{weekNum}/{dayNum}`.
- Today: `GET /curriculum/today` (keeps plan-step sync write).
- Completion/progress: existing `completeConcept`, `gradeQuickCheck`, `submitReflection`, task hint/run/grade/attempt, understanding feedback, spaced reviews.

Concept selection uses stable string `concept.id`; week/day navigation uses `week_number`/`day_number`. Prerequisite/lock state comes from the API (`user_status`), never recomputed from a second source.

## 4. Compatibility routing

| Legacy route | Redirect target |
|---|---|
| `/today` | `/my-learning?view=today` |
| `/curriculum` | `/my-learning?view=week` |
| `/curriculum/week/[weekNum]` | `/my-learning?view=week&week=N` |
| `/curriculum/day/[weekNum]/[dayNum]` | `/my-learning?view=day&week=N&day=D` |
| `/plan/[id]/syllabus` | `/my-learning?view=syllabus&plan=ID` |

Legacy `page.tsx` files are replaced with thin server components using `redirect()`; the original client implementations are not kept as second copies.

## 5. Security and access

- Add `/my-learning` to `routeSecurity.ts` allowlist for `student` and `head_admin`.
- Page uses `enforceRoleAccess(router, ["student","head_admin"])` like Today/Curriculum/Day.
- Legacy redirects rely on existing middleware auth; no `ALLOW_DRAFT_CONTENT` change.
- Domain authoring guards remain server-side (`_raise_if_domain_in_authoring`).

## 6. UI principles

Bright-only, existing Tailwind tokens, Lucide icons, responsive grid, visible focus rings, keyboard-accessible buttons and tabs, no dark-mode switcher, no repeated cards, no decorative clutter. The header answers: current semester/week, what to learn now, what is done, what is next, and mastery signal.

## 7. What is intentionally not changed

Backend curriculum APIs/services, DB schema/rows, admin and college-admin syllabus authoring pages, `/assistant`, `/agents`, Pilot workspace, authentication architecture, security middleware.
