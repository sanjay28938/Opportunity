# OpportunityAI Main — Phase 2A Browser Audit Report

**Audit Date:** 2026-12-07  
**Audited Application:** OpportunityAI Main (`http://localhost:3000` frontend, `http://127.0.0.1:8000` API)  
**Pilot Separation:** Pilot ports `8001` (PID `2540`) and `3001` (PID `13016`) remained completely untouched.  
**Live Database Preservation:** Backend ran ephemerally against an isolated SQLite backup clone (`main_audit_clone.db`) in artifact scratch storage. Live `D:\Opportunity\backend\opportunity.db` remained **100% unmodified** before and after (`88,674,304` bytes; SHA-256 `1666E14B3801738A4B16A8C7ADC3FCB8C259F0A60C6291B4FAACFFDC27C1F970`). Temporary audit servers on `8000` and `3000` were stopped cleanly after the audit.  
**Host-Verified Origin:** `http://localhost:3000` (`blocked_origins: none`).  
**Viewports Tested:** Desktop (`1440×900`) and Mobile (`390×844`).  
**Security Note:** Temporary `@example.com` audit test accounts were used solely on the disposable clone; zero credentials, JWTs, API keys, or student emails are included in screenshots or this report.

---

## 1. Executive Audit Summary

- **Routes Audited:** `16` distinct Main frontend pages across Unauthenticated, Student (new signup + onboarding + enrolled), and Head Admin roles.
- **Browser Console Errors (`console.error` / `pageerror`):** `0` uncaught JS console errors across audited routes.
- **Network Failures (`>= 400` HTTP responses):** `0` failed client API calls captured on `/projects`, `/portfolio`, `/admin`, `/admin/syllabus`, `/admin/pilot`, `/dashboard`, `/curriculum`; `1` cancelled Next.js RSC prefetch (`GET /diagnostic/result/16?_rsc=n7aq1 -> net::ERR_ABORTED`) during client navigation. (Note: inline API validation rejection occurred on `/curriculum/day/1/1` `UnderstandingPulse` and on `@example.invalid` auth submissions.)
- **Top Critical / High Findings:**
  1. **UnderstandingPulse Feedback Submission Broken** on `/curriculum/day/1/1` (enum mismatch error surfaced in red banner).
  2. **Concept Reader Section 1 `: undefined` + Cross-Domain Text Leak**: Title renders trailing `: undefined` in all 4 adaptive modes; Master mode leaks JS/Node `"V8 bytecode disassembly"` on a Java concept; all 4 modes show identical analogy copy.
  3. **Projects & Portfolio Broken Catalog + Duplicate Navbar + Dark-Mode Surfaces**: `/projects`, `/projects/[slug]`, and `/portfolio` render **two stacked `<banner>` navbars**, dark `bg-slate-950`/`bg-slate-900` panels inside the bright shell, `24` identical `"Full Stack Capstone System"` placeholder cards with `0` milestones/`0` prerequisites, broken domain filtering (`Java Developer (6)` still displays `18` duplicate placeholders), and `/portfolio` lacks a Badges section.
  4. **Admin Syllabus Concept Review Modal Defects** (`/admin/syllabus`): Section 2 renders literal `[object Object]` bullets, Section 4 prints raw JSON, `Req Fields ✓` falsely passes on malformed 4-section cards, Section 3 renders a dark terminal block, and Day Drills display raw Markdown.
  5. **TaskCard Raw Markdown & Misleading Sandbox Label** (`/curriculum/day/1/1`): Literal `###`, backticks, and `- ` bullets display instead of rendered Markdown, and a Java task footer states `(Python, Node.js, SQLite)`.
  6. **VisualizerHost Dark Theme Violation** (`VisualizerHost.tsx` + console card in `ConceptReader.tsx`): Dark `bg-slate-950`/`bg-slate-900` boxes inside the bright modal (`VisualizerHost` step index **does** cleanly reset from Step 3 to Step 1 on Concept 1 -> Concept 2 transition).
  7. **BCA/MCA Semester Onboarding & Path UI Missing**: `/onboarding` has no `current_semester` (Sem 1–6) or `degree_duration_years` inputs, and `/curriculum` renders a flat 26-week list rather than semester sets or `student_paths` progression.
  8. **Pilot UI Leaked into Main**: `StudentPilotFeedbackWidget` (`"14-Day Pilot Feedback: Day 1"`) appears in `/curriculum/day/1/1`; `14-Day Pilot` (`/admin/pilot`) appears in Main's `AdminNav` and renders an active route with a broken KPI counter (`0 requires intervention` vs `60` flagged students).

---

## 2. Route-by-Route Audit Matrix

| # | Route | Role | Status | Console Errors | Failed HTTP | Primary Findings |
|---|---|---|---|---:|---:|---|
| 1 | `/` | Unauthenticated | **PASS** | `0` | `0` | Clean bright UI (`bg-slate-50`), responsive desktop/mobile, working CTAs. |
| 2 | `/login`, `/signup` | Unauthenticated | **FAIL** | `0` | `0` | Pydantic `EmailStr` rejects RFC 2606 `@example.invalid` test addresses; intermittent desktop hydration flash shows hamburger icon at `1440px` on `/login`. Normal `@example.com` signup/login succeeds. |
| 3 | `/onboarding` | Student | **FAIL (Gap)** | `0` | `0` | Steps 1–5 submit cleanly, **but missing `current_semester` and `degree_duration_years` inputs** for BCA/MCA. Domain statuses (`4` Active, `1` Authoring, `5` Coming Soon) work as intended. |
| 4 | `/diagnostic` | Student | **PASS** | `0` | `0` (`1` aborted `_rsc`) | `"Start Learning from Scratch"` completes readiness orientation (`/diagnostic/result/16`). Student RBAC redirect from `/admin` -> `/dashboard` passes cleanly. |
| 5 | `/dashboard`, `/today` | Student | **PASS (Copy issue)** | `0` | `0` | Clean bright light cards & mobile responsiveness; `/today` states `"6-month roadmap"` while Java onboarding/diagnostic states `8 months` (`4 Semester Sets`). |
| 6 | `/curriculum`, `/curriculum/week/1` | Student | **FAIL** | `0` | `0` | `SpacedReviewQueueCard` renders cleanly; **missing semester/student-path progression** (flat 26-week list). Week 1 Day 1 inaccurately says `"0 practice tasks"` when Day 1 unlocks a task. |
| 7 | `/curriculum/day/1/1` | Student | **FAIL** | `0` | Inline UI error | Concept Reader `: undefined` title suffix & JS `V8` copy leak; `VisualizerHost` + Console Output violate bright-only UI (`bg-slate-950`/`bg-slate-900`); `VisualizerHost` step reset passes; Quick Check `3/3` passes; `UnderstandingPulse` fails validation; `TaskCard` shows raw Markdown + `(Python, Node.js, SQLite)`; Pilot feedback widget leaked. |
| 8 | `/projects` | Student | **FAIL** | `0` | `0` | Duplicate navbar (`x2`), dark-theme panels inside light shell, `24` identical `"Full Stack Capstone System"` placeholder cards, broken `Java Developer (6)` filter (`18` cards shown). |
| 9 | `/projects/[slug]` | Student | **FAIL** | `0` | `0` | Tested `/projects/capstone-proj-1795011080`: duplicate navbar (`x2`), dark-theme shell, placeholder description (`0` milestones, generic `3` defense questions). |
| 10 | `/portfolio` | Student | **FAIL** | `0` | `0` | Duplicate navbar (`x2`), dark-theme shell, empty `"Projects Track"`, **no Badges section** despite `badgesApi` existing. |
| 11 | `/admin` | Head Admin | **PASS** | `0` | `0` | Clean overview metrics (`45` partner colleges, `62` enrolled), bright UI except dark CSV button; minor sub-nav clipping (`Audit Trail` / `Question Bank` hidden behind `>`) and mobile horizontal table scroll. |
| 12 | `/admin/syllabus` | Head Admin | **FAIL** | `0` | `0` | Topic Review modal renders **`[object Object]`** in Section 2, **raw JSON** in Section 4, dark terminal in Section 3, and false green **`Req Fields ✓`** badge; Day Drills show raw Markdown; Week 1 Day 4 has `archived` stub topics (`Header`, `Main`, `Section`). |
| 13 | `/admin/pilot` | Head Admin | **FAIL** | `0` | `0` | Pilot monitoring page + nav link leaked inside Main; `Stuck / At-Risk` KPI says `0 requires intervention` while queue tab lists `60 Students Flagged`; mobile horizontal table overflow. |

---

## 3. Detailed Route Observations & Screenshot Evidence

*(All screenshots captured under `C:\Users\sanju\.gemini\antigravity\brain\43e6102f-39ce-49df-b2d0-b032729e2839\browser_sandbox\screenshots\`)*

### 3.1 Landing (`/`) — **PASS**
- **URL / Role:** `http://localhost:3000/` | Unauthenticated
- **Expected vs Actual:** Bright light `bg-slate-50` canvas, legible typography, clean CTAs (`Get Started — It's Free`, `Log In`, `Sign Up`), zero console/network errors, zero overflow (`1424.8px` desktop, `375.2px` mobile).
- **Evidence:** [Landing Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_2_shot_1.png), [Landing Mobile](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_2_shot_2.png)

### 3.2 Registration & Login (`/signup`, `/login`) — **FAIL (on `.invalid` test addresses; `@example.com` passes)**
- **URL / Role:** `http://localhost:3000/signup`, `http://localhost:3000/login` | Unauthenticated
- **Expected vs Actual:** Forms load cleanly (`200 OK`) on desktop and mobile. Submitting RFC 2606 `@example.invalid` test emails fails Pydantic `EmailStr` validation (`"The part after the @-sign is a special-use or reserved name..."`). Registering with `@example.com` (`CAMPUS-2026`, consent checked) cleanly redirects to `/onboarding`. Minor intermittent hydration issue noticed at `1440×900` on `/login` showing the mobile hamburger button instead of desktop auth links.
- **Evidence:** [Login Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_4_shot_1.png), [Login Mobile](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_4_shot_2.png), [Signup Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_4_shot_3.png), [Signup Mobile](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_4_shot_4.png)

### 3.3 BCA/MCA Onboarding & Diagnostic (`/onboarding`, `/diagnostic`) — **FAIL (Missing Semester Fields)** / **PASS (Diagnostic & RBAC)**
- **URL / Role:** `http://localhost:3000/onboarding`, `http://localhost:3000/diagnostic` | Student
- **Expected vs Actual:**
  - **Defect:** Step 1 asks `Course` (`BCA`/`MCA`) and `Current Year of Study` (`1st`–`3rd Year` / `1st`–`2nd Year`), **with no `current_semester` (Sem 1–6 / Sem 1–4) or `degree_duration_years` input**, preventing semester-level personalization.
  - **Intentionally Unfinished (Not a bug):** Step 2 properly displays `4` active tracks, `1` `Curriculum in Authoring` (`Forward Deployed Engineer`), and `5` `Proposed Track • Coming Soon` tracks.
  - Completing onboarding + `"Start Learning from Scratch"` on `/diagnostic` cleanly navigates to `/diagnostic/result/16`. Navigating directly to `/admin` as a student safely redirects to `/dashboard`.
- **Evidence:** [Onboarding Step 1](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_8_shot_2.png), [Domains Step 2](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_10_shot_1.png), [Duration Step 4](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_14_shot_1.png), [Diagnostic](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_18_shot_1.png), [Student Admin RBAC Redirect](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_18_shot_2.png)

### 3.4 Student Dashboard & Today (`/dashboard`, `/today`) — **PASS (with Copy Mismatch)**
- **URL / Role:** `http://localhost:3000/dashboard`, `http://localhost:3000/today` | Student
- **Expected vs Actual:** Both pages maintain bright-only surfaces (`0` dark classes) and zero horizontal overflow on desktop and mobile. Minor product inconsistency: `/today` empty state copy asks students to generate a `"6-month roadmap"` even though the onboarded Java track was configured as `8 months` (`4 Semester Sets`). ("Generate my plan" was intentionally not clicked to avoid invoking Gemini endpoints.)
- **Evidence:** [Dashboard Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_41_shot_1.png), [Dashboard Mobile](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_41_shot_2.png), [Today Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_41_shot_3.png), [Today Mobile](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_41_shot_4.png)

### 3.5 Curriculum Roadmap & Week View (`/curriculum`, `/curriculum/week/1`) — **FAIL**
- **URL / Role:** `http://localhost:3000/curriculum`, `http://localhost:3000/curriculum/week/1` | Student
- **Expected vs Actual:** `SpacedReviewQueueCard` renders `"Spaced Retention Reviews"` (`All caught up!`) cleanly, **but** `/curriculum` displays only a flat `26`-week list (`0 of 182 Days Completed`) with no BCA/MCA semester groupings or `StudentPath` progression. On `/curriculum/week/1`, Day 1 displays `"3 concepts · 0 practice tasks · 2 prep items"`, conflicting with Day 1's actual practice task.
- **Evidence:** [Curriculum Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_43_shot_1.png), [Curriculum Mobile](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_43_shot_2.png), [Week 1 Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_43_shot_3.png), [Week 1 Mobile](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_43_shot_4.png)

### 3.6 Day Lesson, Concept Reader, Visualizers, Quick Checks & Tasks (`/curriculum/day/1/1`) — **FAIL**
- **URL / Role:** `http://localhost:3000/curriculum/day/1/1` | Student
- **Expected vs Actual:**
  - **Concept Reader (`ConceptReader.tsx`):** Adaptive Teaching Modes (`Beginner` / `Intermediate` / `Advanced` / `Master`) switch tabs and `Go Deeper` tabs work cleanly, **but**:
    - Section 1 headings append literal **`: undefined`** across all 4 modes.
    - Master mode subtitle reads *"Engine internals, V8 bytecode disassembly & high-concurrency tradeoffs"* on a **Java** lesson.
    - All 4 adaptive tiers reuse identical analogy text.
  - **Code Console & Interactive Visualizer (`VisualizerHost.tsx`):**
    - Functional step advancement (`Step 1` -> `Step 3`) and concept-switch reset (Concept #1 `Step 3` -> Concept #2 `Step 1 of 4`) **work**.
    - **Bright-theme failure:** Both `VisualizerHost` (`bg-slate-950`, `bg-slate-900`, `bg-slate-800`) and Console Output (`bg-slate-900`) render dark surfaces inside the light modal.
  - **Quick Checks:** Completing Concepts #1–#3 Quick Checks succeeds (`3/3 Done`) and unlocks Engineering Task `#d1_w1d1_task`.
  - **UnderstandingPulse (`UnderstandingPulse.tsx`):** Clicking `"Yes, it clicked!"` triggers inline Pydantic validation error: `"Input should be 'helped_understand', 'still_confused', 'need_simpler_explanation', 'need_visual_example' or 'need_practical_example'"`.
  - **TaskCard (`TaskCard.tsx`):** `task.statement` displays literal `###`, backticks, and `- ` bullets (raw Markdown), and the Java task footer incorrectly states `(Python, Node.js, SQLite)`.
  - **Pilot Widget Leakage:** `14-Day Pilot Feedback: Day 1` renders at the bottom of the Main curriculum day page.
- **Evidence:** [Day 1 Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_45_shot_1.png), [Visualizer Dark Shell](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_49_shot_1.png), [Concept #2 Reset](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_53_shot_1.png), [Raw Markdown TaskCard](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_57_shot_1.png), [UnderstandingPulse Error](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_57_shot_2.png)

### 3.7 Projects & Portfolio (`/projects`, `/projects/[slug]`, `/portfolio`) — **FAIL**
- **URL / Role:** `http://localhost:3000/projects`, `http://localhost:3000/projects/capstone-proj-1795011080`, `http://localhost:3000/portfolio` | Student
- **Expected vs Actual:**
  - All three pages render **duplicate stacked `<banner>` navbars** inside nested `<main>` wrappers.
  - All three pages violate the Universal Bright Light Theme with full dark-mode surfaces (`bg-slate-950`, `bg-slate-900`, `bg-slate-800`, `dark:`).
  - `/projects` lists `24` duplicate placeholder cards titled `"Full Stack Capstone System"` (`0 Milestones`, `0 Prerequisites`); clicking `Java Developer (6)` shows `18` identical placeholder cards instead of `6` filtered Java projects.
  - `/portfolio` shows `0` stats, empty `"Projects Track"`, and omits any Badges / `badgesApi` UI section.
- **Evidence:** [Projects Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_59_shot_1.png), [Projects Mobile](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_59_shot_2.png), [Project Detail Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_59_shot_3.png), [Portfolio Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_59_shot_5.png)

### 3.8 Admin Console, Syllabus Management & Pilot (`/admin`, `/admin/syllabus`, `/admin/pilot`) — **PASS (`/admin`)** / **FAIL (`/admin/syllabus`, `/admin/pilot`)**
- **URL / Role:** `http://localhost:3000/admin`, `http://localhost:3000/admin/syllabus`, `http://localhost:3000/admin/pilot` | Head Admin (`audit.admin@example.com`)
- **Expected vs Actual:**
  - **`/admin`:** Loads with `0` console/HTTP errors (`45` Partner Colleges, `62` Enrolled), bright cards (aside from dark CSV button), minor sub-nav horizontal clipping (`Audit Trail` / `Question Bank` pushed right) and mobile table horizontal overflow. `14-Day Pilot` link appears inside Main `AdminNav`.
  - **`/admin/syllabus`:** Studio filters load (`Full Stack` `6.4%` published, `Java` `7.3%` published, `Python` `89.4%` published, `FDE` `0%` published, `5` coming-soon domains at `546` concepts each). Opening the **Topic Review Modal** (`Java Developer -> W1D1 -> Topic 1`) exposes severe formatting bugs:
    - Section 2 renders **`[object Object]`** bullets (`×3`).
    - Section 4 renders **raw JSON** (`{"misconception":...,"truth":...,"correction":...}`).
    - `Req Fields ✓` falsely shows green despite malformed/missing sections (`~1.1 min read`, `QUALITY ISSUES DETECTED`).
    - Section 3 renders a dark `bg-slate-900` terminal card; Day Challenge cards show raw Markdown (`### Scenario`, backticks); Week 1 Day 4 in Full Stack contains `archived` stub topics (`Header`, `Main`, `Section`).
  - **`/admin/pilot`:** Renders active Pilot telemetry inside Main (`62` participants, `2` active within 7 days, `1` feedback report), with a contradictory KPI (`Stuck / At-Risk` = `0 requires intervention` vs `Stuck Students & Interventions 60` tab) and mobile horizontal table overflow.
- **Evidence:** [Admin Desktop](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_123_shot_1_admin_desktop.png), [Admin Mobile](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_123_shot_2_admin_mobile.png), [Syllabus Java W1](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_128_shot_1_admin_syllabus_java_w1.png), [Topic Modal Defect (`[object Object]` & Raw JSON)](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_128_shot_2_admin_syllabus_modal_top.png), [Admin Pilot Mobile](file:///C:/Users/sanju/.gemini/antigravity/brain/43e6102f-39ce-49df-b2d0-b032729e2839/browser_sandbox/screenshots/step_132_shot_3_admin_pilot_mobile.png)

---

## 4. Prioritized Issue Registry

### Critical
1. **`UnderstandingPulse` Broken Payload (`ConceptReader.tsx` / `UnderstandingPulse.tsx`):** `"Yes, it clicked!"` sends a rejected feedback choice enum (`Input should be 'helped_understand'...`), breaking student comprehension feedback capture.
2. **Broken Project Catalog & Filtering (`/projects`, `/projects/[slug]`):** All `24` cards render duplicate `"Full Stack Capstone System"` placeholders with `0` milestones, and domain filter buttons do not filter cleanly.

### High
3. **Topic Review Modal Serialization & Validation Defects (`/admin/syllabus`):** Section 2 displays `[object Object]`, Section 4 displays raw JSON, and `Req Fields ✓` falsely passes malformed concepts.
4. **Concept Reader `: undefined` Title Suffix & Cross-Domain Text Leak (`ConceptReader.tsx`):** Section 1 prints `: undefined`, Master tier references `V8 bytecode disassembly` on Java lessons, and analogy copy repeats across all 4 tiers.
5. **Universal Bright-Theme Violations (`DESIGN_SYSTEM.md`):** `VisualizerHost.tsx`, `ConceptReader` console/terminal cards, `/admin/syllabus` CLI box, `/projects`, `/projects/[slug]`, and `/portfolio` render forbidden dark `bg-slate-950` / `bg-slate-900` / `dark:` surfaces.
6. **Duplicate Nested Navbar on `/projects`, `/projects/[slug]`, `/portfolio`:** Double `<Navbar>` banners rendered simultaneously.
7. **Raw Markdown Rendering (`TaskCard.tsx` & `/admin/syllabus` Day Drills):** Literal `###`, backticks, and `- ` bullets displayed instead of formatted HTML; Java task card displays `(Python, Node.js, SQLite)`.
8. **Missing BCA/MCA Semester Onboarding & Roadmap Integration:** No `current_semester` / `degree_duration_years` UI fields; `/curriculum` omits `StudentPath` semester groupings and `/portfolio` omits Badges.

### Medium
9. **Pilot UI Leakage & Contradictory KPI in Main:** `StudentPilotFeedbackWidget` renders in student Day 1 view; `/admin/pilot` and its `AdminNav` link exist in Main with `0 requires intervention` vs `60` flagged students.
10. **Navigation & Metadata Inconsistencies:** Week 1 Day 1 reports `0 practice tasks`; `/today` states `"6-month roadmap"` vs Java's `8-month` track; `/admin` sub-nav clips right-hand items at `1440px`; mobile tables on `/admin` and `/admin/pilot` overflow horizontally.

### Low
11. **Auth Edge Cases:** Intermittent desktop header hamburger render on `/login` (`1440px` unauthenticated); RFC 2606 `.invalid` domain rejection on test fixtures (documented constraint of `EmailStr`).

---

## 5. Recommended Repair Sequence

1. **Phase 2B (Hygiene, DB Integrity, Zero-Paid-AI & Test Isolation — First):** Clean workspace clutter, archive/separate Pilot UI (`StudentPilotFeedbackWidget`, `/admin/pilot`), repair DB FKs & Alembic drift, switch to zero-paid-AI deterministic mode.
2. **Phase 3 (Onboarding & BCA/MCA Multi-Semester Wiring):** Add `current_semester` / `degree_duration_years` inputs to `/onboarding`, wire `student_paths` into `/curriculum` and `badges` into `/portfolio`, align duration copy across `/today`, `/dashboard`, and `/curriculum/week/*`.
3. **Phase 4 (Curriculum Content & Project Catalog Repair):** Populate genuine multi-domain `project_templates` + fix domain filters; clean Concept Reader `: undefined` / cross-domain Java/V8 copy; remediate `draft` Python/Full Stack days & archived stubs.
4. **Phase 5 (Frontend UX & `DESIGN_SYSTEM.md` Enforcement):**
   - Fix `UnderstandingPulse` choice enum, duplicate `<Navbar>` wrappers on `/projects*` & `/portfolio`, and `TaskCard` Markdown rendering + language footer.
   - Refactor `VisualizerHost.tsx`, console blocks, `/projects*`, and `/portfolio` to 100% bright light theme.
   - Fix `/admin/syllabus` Topic Review modal object/JSON formatting and `Req Fields` accuracy, plus responsive tables/`AdminNav` overflow.
5. **Phase 6 (Post-Fix Regression & Production Build):** Re-verify every failed route across desktop/mobile on isolated clone, then validate `npm run build` on Main.
