# OpportunityAI — Browser Walkthrough & Content Correctness Report

**Date:** 2026-12-12
**Session:** authenticated as Main student `demo@opportunityai.org` (user_id 2, domain 3 — Full Stack Web Developer)
**Method:** in-app Chromium browser, real session cookie established via `/api/auth/session`, every static route visited, console + Network captured, plus read-only DB analysis of weeks/days/concepts/tasks.

---

## 1. Executive summary

| Area | Result |
|---|---|
| Curriculum weeks | **26 / 26 cards now render** in `/curriculum` (previously 2). Confirmed in browser and via API. |
| Static pages crawled | 38 routes; 36 rendered without console errors; **1 broken link (`/placements` 404)**; 1 expected 403 (`/diagnostic/result/1`). |
| Role-gated pages | `/admin/*` and `/hr/*` correctly redirect a student to `/dashboard` — no privilege leak. |
| Day/concept pages | Open days render correct concepts, tools, tasks and wrap-up; later days are locked by sequential progress (by design). |
| Content correctness | Week/day titles and topic alignment are correct; roadmap concepts are appended to pre-existing concepts. |
| Repetition | **High**: 546 groups of byte-identical `content_blocks`; generic concept titles repeated 20–25× across domains; each roadmap topic title repeated 5× (one per learning phase). |

---

## 2. Page-by-page browser results

### 2.1 Student-accessible pages (all clean unless noted)

| Route | Final URL | Console errors | Notes |
|---|---|---|---|
| `/dashboard` | `/dashboard` | none | renders |
| `/today` | `/today` | none | renders, 10k chars |
| `/curriculum` | `/curriculum` | none | **26 week cards**, 0/182 days completed |
| `/curriculum/week/1` | same | none | Week 1, 7 daily drills |
| `/curriculum/week/26` | same | none | Week 26, 7 daily drills, "Interview Preparation and Portfolio" |
| `/curriculum/day/1/1` | same | none | Day 1 renders with 5 concepts and gated tasks |
| `/curriculum/day/1/2` | same | none | renders |
| `/curriculum/day/1/7`, `/curriculum/day/26/7` | same | none | "This Day is Locked" — sequential unlock, expected |
| `/projects` | same | none | renders |
| `/portfolio` | same | none | renders (sparse/empty state) |
| `/placements` | same | **404** | **BROKEN**: navbar link points to a route that does not exist |
| `/ideas` | same | none | renders |
| `/community` | same | none | renders |
| `/assistant` | same | none | renders |
| `/agents` | same | none | renders |
| `/profile` | same | none | renders |
| `/settings` | same | none | renders |
| `/change-password` | same | none | renders |
| `/onboarding` | same | none | renders |
| `/privacy` | same | none | renders |
| `/diagnostic` | same | none | renders |
| `/diagnostic/test` | same | none | renders |
| `/diagnostic/result/1` | same | 403 | **Expected**: "Access denied to another student's test results" — tenant isolation works |
| `/verify/test` | same | none | renders |
| `/login`, `/signup` | same | none | public pages render |

### 2.2 Role-gated pages (student session)

All of `/admin`, `/admin/colleges`, `/admin/syllabus`, `/admin/audit`, `/admin/approvals`, `/admin/test-sets`, `/admin/milestones`, `/admin/pilot`, `/admin/admins`, `/admin/hr-approvals`, `/admin/shortlists`, `/hr/dashboard`, `/hr/pending`, `/hr/requests/new`, `/college/dashboard`, `/college/ideas`, `/college/cohorts` redirected to `/dashboard` with no console errors. **No unauthorized content was exposed.**

---

## 3. Day / concept correctness

Sample: `/curriculum/day/1/1` rendered:

- Title: "How the Web Works: DNS, HTTP Protocols & HTML5 Semantics"
- Daily goal, prepare checklist (2 items), 5 concepts, gated practice tasks, wrap-up/reflection.
- Concept 5 is the roadmap-derived topic: "How the internet works: clients, servers, DNS, HTTP/HTTPS and browsers" — correctly appended to the 4 pre-existing concepts.
- Practice tasks are gated until all 5 concepts are complete — correct sequencing.

Week 26 renders "Interview Preparation and Portfolio" with 7 days.

**Conclusion:** the displayed content is correct and matches its week/day; no wrong-topic assignment found in the sampled pages.

---

## 4. Repetition analysis (read-only DB)

| Pattern | Count | Assessment |
|---|---|---|
| Duplicate week titles across all domains | 0 | Correct — no repeated week titles. |
| Generic concept titles repeated 20–25× | e.g. "Targeted Code Review & Case Walkthrough" (25), "Recap & Concept Consolidation" (25), "Forward Look & Upcoming Stack Preparation" (25) | **Pre-existing boilerplate** reused across domains — not wrong, but low-value filler. |
| Identical `content_blocks` between concepts | **546 groups** | **High repetition** — the same lesson text is stored many times. |
| Roadmap concept titles repeated 5× | e.g. "pandas, NumPy and data types", "Vector databases, indexing and retrieval" | **By design**: the same topic is studied over 4–5 phases (concept, guided, independent, review, explain-back). Titles are identical, which looks duplicated to a student. |
| Duplicate task titles | 0 | Correct. |

Recommendation (not applied): prefix roadmap concept titles with their phase, e.g. `Guided walkthrough — <topic>`, so each repeated day reads as a distinct step instead of a duplicate. The 546 identical content-block groups are pre-existing and would require a content rewrite, not a security fix.

---

## 5. Issues found in this walkthrough

| # | Severity | Issue | Status |
|---|---|---|---|
| W1 | MEDIUM | Navbar "Placements" link → `/placements`, which does not exist (404). | Reported; not changed (creating a page or removing a nav link is a product decision). |
| W2 | LOW | `/diagnostic/result/1` shows 403 for another student's result — correct behaviour, but a raw error reads as a broken page. | Expected; safe. |
| W3 | MEDIUM | 546 duplicate content-block groups and repeated generic concept titles. | Reported; content rewrite needed. |
| W4 | LOW | Roadmap topic titles repeat 5× with no phase label. | Reported; title-format change recommended. |
| W5 | — | No CORS/console/network failures on any authenticated page. | Clean. |

---

## 6. Verification evidence

- Browser session: `/api/auth/session` → `{"authenticated":true,"role":"student","must_change_password":false}`, status 200.
- `/curriculum`: 26 `View Week N Drills` links counted in the accessibility tree.
- API: `/curriculum/weeks?domain_id=3` returns 26 weeks.
- No failed API requests on the 18 core student pages.
- All DB checks read-only; no rows modified by this walkthrough.
