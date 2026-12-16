# OpportunityAI — My Learning UI Polish & Student Browser QA Report

**Project:** `D:\Opportunity` (Main OpportunityAI only)  
**Scope:** `/my-learning?view=syllabus` and `/my-learning?view=week&week=1` in [my-learning/page.tsx](file:///d:/Opportunity/frontend/src/app/my-learning/page.tsx).  
**Safety & Functional Boundaries:** Curriculum content, prerequisites/dependency graphs, unlocking rules, student progress/completion records, CUI calculations, database records, authentication/security settings, and `D:\Opportunity-Pilot` were left completely untouched.

---

## 1. Original Visual & Structural Issues (Verified in Student BEFORE Captures)

1. **Nested `<main>` Double Container:** `my-learning/page.tsx` wrapped its page inside a second `<main className="mx-auto max-w-6xl space-y-5 px-4 py-6">` inside `app/layout.tsx`'s `<main>`, shrinking desktop content from `1280px` to `1152px` (`mainCount = 2`) with extra nested padding on desktop, tablet, and mobile.
2. **Weekly Plan (`?view=week&week=1`):**
   - **Isolated Day 7:** On a `lg:grid-cols-3` (and `md:grid-cols-2`) grid, Days 1–6 filled full rows while **Day 7** sat stranded alone in column 1 (`351.5px` wide at `1440px`, `309.6px` wide at `768px`) leaving empty columns beside it.
   - **Truncated Descriptions:** `line-clamp-2` cut off every day's `goal` description mid-sentence.
   - **Uneven Heights & Unaligned Footers:** Unlocked Day 1 (`180.8px`) was taller than Locked Days 2–7 (`151.2px`) with no aligned card footer or locked-state explanation.
   - **Week Selector Navigation Bug:** Clicking `W1`–`W26` in `"Weekly learning plan"` called `go("day", w.week_number, 1)`, ejecting students out of Weekly View instead of switching weeks within `?view=week`, while `flex-wrap min-w-16` produced irregular rows (`15+11` on desktop, `8+8+8+2` on tablet).
3. **Full Syllabus (`?view=syllabus`):**
   - **Crowded Inline Prerequisite IDs:** Concept links rendered inline with `Prereq: d3_w1d1_c4, d3_w1d2_c1...` directly beside the clickable concept title, creating visual noise and uneven vertical wrapping (`211.2px` to `259.2px` at `1440px`).
   - **Isolated Day 7 & Cramped Card Density:** Tight `p-3` cards lacked task/duration metadata, left Day 7 dangling in column 1 of 2 (`md:grid-cols-2`), used a raw Unicode `→` in `Open day →`, and had no Prev/Next week arrows or synced phase navigation.
4. **Overlapping Floating `Refresh` Button:** `fixed bottom-5 right-5` on `Refresh` sat at the same coordinates as the global `Agent Console` dock button.

---

## 2. Files Changed

- [my-learning/page.tsx](file:///d:/Opportunity/frontend/src/app/my-learning/page.tsx)
  - Replaced nested `<main>` with `<div className="space-y-6 min-w-0">` (`mainCount` reduced from `2` to `1`).
  - Relocated `Refresh data` into the My Learning header card beside Semester Progress so it no longer collides with `Agent Console`.
  - **Weekly View (`view === "week"`):**
    - Updated `W1..W26` week grid to `grid-cols-4 sm:grid-cols-7 lg:grid-cols-[repeat(13,minmax(0,1fr))] gap-2` (2 exact rows of 13 on desktop) and fixed click handling to navigate inside Weekly View (`go("week", w.week_number, 1)`).
    - Upgraded Week header with `Week {n}` pill badge, completion counter, readable full `goal`, and labeled `Prev` / `Next` week controls.
    - Applied balanced responsive grid (`grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 items-stretch`) where the unpaired 7th day spans `md:col-span-2 lg:col-span-3` as a full-width `"Weekly Consolidation"` card.
    - Removed `line-clamp-2` so full day goals display cleanly without truncation; aligned equal-height card footers (`h-full flex flex-col justify-between`) showing `concepts`, `tasks`, `estimated_minutes`, `Open Day` button (with Lucide `ChevronRight`) for unlocked days, and `Lock` + `"Complete previous day to unlock"` for locked days.
  - **Syllabus View (`view === "syllabus"`):**
    - Added Month range labels (`Month 1 (W1–4)` .. `Month 6 (W22–26)`), Week pills with per-week `done/days` counters, and synchronized `Prev` / `Next` week navigation (`selectSyllabusWeek`).
    - Upgraded Syllabus day cards to `p-5 rounded-2xl`, showing `Day {n}`, `concepts · min` metadata, `<StatusBadge />`, readable day goal, structured numbered concept list rows (`BookOpen` Lucide icon), aligned footer (`tasks` count + `Open Day` or lock notice, removing raw Unicode `→`), and `md:col-span-2` span on Day 7 with a 2-column internal concept grid.
    - Moved prerequisite IDs out of inline concept rows into an accessible collapsible `<details>` disclosure (`Prerequisites ({count})`) per day, showing both resolved concept titles (`conceptTitleById`) and subtle monospace IDs when expanded.
    - Updated `"Complete 26-week matrix"` table cells with clean spacing and clickable week buttons (`selectSyllabusWeek`).

---

## 3. Automated Checks & Guardrails

Executed after the final edit to `frontend/src/app/my-learning/page.tsx`:
- **Design System Guardrails (`check_my_learning_guardrails.py`):** `dark_mode: 0`, `native_dialogs: 0`, `raw_arrows: 0` (`OK`).
- **Frontend Security Tests (`node --test tests/sec010.test.mjs tests/sec013.test.mjs`):** **20 passed, 0 failed**.
- **TypeScript (`npx tsc --noEmit`):** Exit code **0**.
- **Production Build (`npm run build`, Next.js `16.5.1`):** Exit code **0** (`44` routes built cleanly).
- **Database Integrity (read-only post-QA):** `PRAGMA integrity_check` = `ok` (`users`: `126`).

---

## 4. Authenticated Student Browser Verification (`http://localhost:3000`)

All checks ran read-only under the authenticated Main student session (`BCA · Full Stack Web Developer · Month 1, Week 1 of 26`, student navbar without `Admin Console`).

### 4.1 Responsive Measurements Across `1440px`, `768px`, and `390px`

| View & Viewport | `<main>` Count | `html` Right Bound | Day 1–6 Grid Layout | Day 7 Width / Span | Overflow / Clipping |
| --- | --- | --- | --- | --- | --- |
| **Syllabus — `1440x900`** | `1` (was `2`) | `1424.8 <= 1440` | 2-col (`w=575.2`, matched row heights `540.1`, `549.25`, `540.15`) | `1166.4px` (`md:col-span-2`, full width) | `0` overflow; `0` clipped text |
| **Syllabus — `768x1024`** | `1` | `752.8 <= 768` | 2-col (`w=319.6`) | `655.2px` (`md:col-span-2`, full width) | `0` overflow |
| **Syllabus — `390x844`** | `1` | `375.2 <= 390` | 1-col (`w=301.6`) | `301.6px` (1-col) | `0` overflow (`table` inside scroll wrapper) |
| **Weekly — `1440x900`** | `1` (was `2`) | `1424.8 <= 1440` | 3-col (`w=378.1`, equal height `293.4px` on Rows 1–2) | `1166.388px` (`lg:col-span-3`, full width) | `0` overflow; `0` truncation |
| **Weekly — `768x1024`** | `1` | `752.8 <= 768` | 2-col (`w=319.6`, equal row heights `307`, `316.15`) | `655.2px` (`md:col-span-2`, full width) | `0` overflow |
| **Weekly — `390x844`** | `1` | `375.2 <= 390` | 1-col (`w=301.6`) | `301.6px` (1-col) | `0` overflow |

### 4.2 Functional & Interactive Checks
- **Prerequisite Disclosure (`?view=syllabus`):** Expanded Day 2's `Prerequisites (4)` `<details>` panel cleanly (`open=""`), verifying readable titles + monospace IDs (`d3_w1d1_c4`, `d3_w1d2_c1`, `d3_w1d2_c2`, `d3_w1d2_c3`), then collapsed cleanly.
- **Month & Syllabus Week Navigation (`?view=syllabus`):** Switched `Month 2` (Week 5) -> `Next syllabus week` (Week 6) -> `Previous syllabus week` (Week 5) -> `Month 1` (Week 1) cleanly.
- **Weekly Navigation (`?view=week`):** Week buttons `W1..W26` rendered in 2 equal rows of 13 on `1440px`. Clicking `W2` kept `?view=week&week=2` (`CSS Fundamentals and Layout`), `Next week` advanced to `week=3` (`JavaScript Fundamentals`), and `Previous week` returned to `week=1`.
- **Locked-Day Behavior:** Verified Day 1 rendered `Available` + `Open Day` button, while Days 2–7 rendered `Locked` + `"Complete previous day to unlock"` with `0` `Open Day` buttons.
- **Open Day Action:** Clicking Day 1's `Open Day` navigated cleanly to `/my-learning?view=day&week=1&day=1` (`How the Web Works: DNS, HTTP Protocols & HTML5 Semantics`); header `Refresh data` button operated cleanly.
- **Console & Network Audit:** **0** console errors, **0** uncaught page errors, and **0** HTTP `>= 400` responses across all tested views and viewports.

---

## 5. Before / After Screenshots

### Full Syllabus (`?view=syllabus`)
- Before `1440px`: [my_learning_syllabus_before_1440.png](file:///d:/Opportunity/docs/screenshots/my_learning_syllabus_before_1440.png)
- After `1440px`: [my_learning_syllabus_after_1440.png](file:///d:/Opportunity/docs/screenshots/my_learning_syllabus_after_1440.png) ([full page](file:///d:/Opportunity/docs/screenshots/my_learning_syllabus_after_1440_full.png))
- Before `768px`: [my_learning_syllabus_before_768.png](file:///d:/Opportunity/docs/screenshots/my_learning_syllabus_before_768.png) | After `768px`: [my_learning_syllabus_after_768.png](file:///d:/Opportunity/docs/screenshots/my_learning_syllabus_after_768.png)
- Before `390px`: [my_learning_syllabus_before_390.png](file:///d:/Opportunity/docs/screenshots/my_learning_syllabus_before_390.png) | After `390px`: [my_learning_syllabus_after_390.png](file:///d:/Opportunity/docs/screenshots/my_learning_syllabus_after_390.png)

### Weekly Plan (`?view=week&week=1`)
- Before `1440px`: [my_learning_week_before_1440.png](file:///d:/Opportunity/docs/screenshots/my_learning_week_before_1440.png) | After `1440px`: [my_learning_week_after_1440.png](file:///d:/Opportunity/docs/screenshots/my_learning_week_after_1440.png)
- Before `768px`: [my_learning_week_before_768.png](file:///d:/Opportunity/docs/screenshots/my_learning_week_before_768.png) | After `768px`: [my_learning_week_after_768.png](file:///d:/Opportunity/docs/screenshots/my_learning_week_after_768.png)
- Before `390px`: [my_learning_week_before_390.png](file:///d:/Opportunity/docs/screenshots/my_learning_week_before_390.png) | After `390px`: [my_learning_week_after_390.png](file:///d:/Opportunity/docs/screenshots/my_learning_week_after_390.png)

---

## 6. Remaining Issues

- **Source Copy Capitalization:** Curriculum week descriptions such as `"understand how the web works and build well-structured pages..."` come directly from stored curriculum text and were preserved verbatim per functional preservation rules (`Do not modify curriculum content`).
- **Global Bottom-Right `Agent Console` Dock on Mobile (`390px`):** At `390x844`, the fixed `Agent Console` button (defined globally in `AgentDockButton.tsx`) still overlaps content positioned near the bottom-right edge while scrolling, though `<main>` bottom padding (`pb-24`) prevents occlusion at full scroll end.
