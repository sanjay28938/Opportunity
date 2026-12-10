# OpportunityAI Main — Phase 2D (`R-14`) Six-Month Curriculum Academic Completeness Audit & Repair Plan

**Audit Mode:** Strictly Read-Only DB Inspection (`?mode=ro`) + Isolated Clone Verification (`qa_r14_clone.db`, `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False`)  
**Workspace:** `D:\Opportunity`  
**Pilot Isolation:** `D:\Opportunity-Pilot` and Pilot services (`127.0.0.1:8001`, `localhost:3001`) untouched.  

---

## 1. Executive Verdict

**VERDICT: NOT ACADEMICALLY READY (Overall Stage: Weeks 1–2 Pilot-Ready; Weeks 3–26 Boilerplate / Unverified Draft Exposure)**

Across all four active career tracks (**Domains 1–4**: Java Developer, Python Developer, Full Stack Web Developer, Data Analyst), **only the first 14 days (Weeks 1–2) contain authentic domain-specific curriculum, multi-paragraph explanations, real coding tasks, and working Socratic hints**. Beyond Day 14 (**Weeks 3–26 / Days 15–182**, representing **92.3%** of the six-month syllabus), the Main database contains **synthesized placeholder/boilerplate lessons, broken or unrelated practice tasks, 100% templated giveaway Quick Checks, missing hints (`168/182` Java tasks), and `draft` days/concepts that leak straight to students** because student-facing APIs filter only `CurriculumWeek.status == 'published'` without checking `CurriculumDay.status` or `Concept.status`.

Additionally, **all `84` Week 2 concepts (`21` per active domain)** lack Quick Checks (`qc = 0`), causing `ConceptReader` to display *"Concept Drill Completed"* immediately while never invoking `completeConcept()`, leaving **Practice Tasks gated/locked** unless manually bypassed or altered. Furthermore, because **3 of the 4 active domains have zero `debug` tasks (`task_type == 'debug'`)** and `compute_composite_understanding_index()` requires **both `transfer` AND `debug` evidence**, Concepts in Java, Full Stack, and Data Analyst remain stuck at `mastery_status = "NOT_STARTED"` (`CUI = None`) and **never auto-schedule Spaced Review items** (`0` rows in `spaced_review_items` in Main DB).

---

## 2. Scope & Exact Audit Methodology

1. **Prior Baseline Reports Reviewed:**
   - [MAIN_PHASE2A_PREFLIGHT_REPORT.md](file:///D:/Opportunity/docs/MAIN_PHASE2A_PREFLIGHT_REPORT.md)
   - [MAIN_PHASE2B_ALL_DOMAIN_VERIFICATION_REPORT.md](file:///D:/Opportunity/docs/MAIN_PHASE2B_ALL_DOMAIN_VERIFICATION_REPORT.md)
   - [MAIN_PHASE2C_BATCH2_R13_COMPLETION_REPORT.md](file:///D:/Opportunity/docs/MAIN_PHASE2C_BATCH2_R13_COMPLETION_REPORT.md)
   - [MAIN_PHASE2C_BATCH3_R15_COMPLETION_REPORT.md](file:///D:/Opportunity/docs/MAIN_PHASE2C_BATCH3_R15_COMPLETION_REPORT.md)
2. **Codebase Inspection (`D:\Opportunity`):** Inspected `domain_registry.py`, `curriculum_service.py`, `curriculum_assembly_service.py`, `curriculum_splitter_service.py`, `profile_service.py`, `plan_service.py`, `understanding_service.py`, `auto_grader_service.py`, `code_runner_service.py`, `pedagogy_registry.py`, `ConceptReader.tsx`, `TaskCard.tsx`, `UnderstandingPulse.tsx`, `SpacedReviewQueueCard.tsx`, `VisualizerHost.tsx`, and `visualizers/registry.tsx`.
3. **Exhaustive Read-Only SQLite Inspection (`file:D:/Opportunity/backend/opportunity.db?mode=ro`):** Audited every row across all `10` domains (`260` weeks, `1,820` days, `6,223` active concepts + `257` archived concepts, `1,823` day tasks, `5,135` active-domain Quick Checks + `2,730` coming-soon Quick Checks) via custom read-only scripts (`r14_academic_audit.py`, `r14_deep_content_inspect.py`, `r14_task_and_qc_samples.py`, `r14_ref_solutions_check.py`).
4. **Isolated Clone Runtime & Headless Chrome Verification (`qa_r14_clone.db`):** Started isolated backend (`127.0.0.1:8000`, `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False`) and built frontend (`localhost:3000`), verifying 5 synthetic BCA/MCA semester/level profiles, hint API errors, spreadsheet task submission, Domain 5–6 guards, `ConceptReader` 0-QC gating, visualizer rendering, and mobile layout (`390×844` & `1440×900`). Temporary servers were stopped immediately afterward.

---

## 3. BCA / MCA Semester-Planning Verification

| Parameter | Spec Expectation | Verified Code / Clone Behavior | Status / Gap |
|---|---|---|---|
| **Degree Scope & Semesters** | BCA = 3 yrs / 6 sem; MCA = 2 yrs / 4 sem | Enforced in `profile_service.py` (`compute_semester_planning_metrics`) and `onboarding/page.tsx`. Existing live DB profiles (`52/52`) still hold `current_semester = NULL` until user confirmation. | **PARTIAL** (Onboarding wired; legacy profiles unconfirmed) |
| **Semester Capacity Window** | `26` calendar wks (`6` months); `18` default usable wks (`16–20`); `5–30` hrs/wk | Verified in `GET /curriculum/path` (`BCA Sem 5, 20h -> 360 hrs/sem`; `MCA Sem 4, 5h -> 90 hrs/sem`; `BCA Sem 2, 30h -> 540 hrs/sem`). | **VERIFIED** in onboarding/path API |
| **Semester Sets vs Remaining Semesters** | Path set count & unit hours must match remaining semesters & capacity | **Mismatch Verified (`python_mast`):** MCA Sem 4 (`1` remaining semester at `5 hrs/wk = 90 hrs`) received `path_set_count = 2` sets totaling `275 hours` (`curriculum_splitter_service.py` branches only on `year_of_study`, ignoring `current_semester` & `available_study_hours_per_semester`). | **P2 GAP** |
| **Starting Knowledge -> Plan & Today Integration** | Advanced/Master/Intermediate students should skip redundant Week 1 basics | **Verified Broken:** Under `AI_MOCK_MODE=true`, `POST /plans/generate` (`python_adv` & `python_mast`) sets `plan_starting_level = "advanced"` / `"master"` yet returns `plan_duration_months = 5` and starts at **`Phase 1: Python Programming Fundamentals & Logic`**. `GET /curriculum/today` starts ALL 5 student levels at **`W1D1`**, and `GET /curriculum/weeks` locks Week 18 (`python_advanced_curr_has_week18_locked = true`). | **P1 GAP** |
| **Resume Actual Learning Position** | Dashboard, Plan, Curriculum, Today track active position consistently | All 5 synthetic accounts resume at `W1D1` from `StudentDayProgress`; `/today` advances sequentially by completed days ONLY from Day 1, detached from `StudentPathSet` boundaries (`set 1` vs `set 2`). | **P2 GAP** |

---

## 4. Ten-Domain Registry & Access-Boundary Matrix

Source of truth: [`domain_registry.py`](file:///D:/Opportunity/backend/app/services/domain_registry.py) + read-only DB inspection + clone API checks.

| ID | Domain Name | Registry Status | Enrollable | Published Weeks (`status`) | Published Days (`status`) | Active Concepts (`status` breakdown) | Total Tasks | Projects (DB vs API) | Student API Exposure Verified |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :--- |
| **1** | Java Developer | `ACTIVE` | Yes | `26` published | `182` published | `546` (`42` published, `504` **draft** + `27` archived) | `182` | `18` synthetic DB / `6` API blueprints | Exposes all 26 weeks & all `504` **draft** concepts |
| **2** | Python Developer | `ACTIVE` | Yes | `26` published | `14` published / **`168` draft** | `1,074` (`1,050` published, `24` **draft** + `100` archived) | `185` | `0` DB / `6` API blueprints | Exposes all 26 weeks including **`168` draft days** (`W3–26`) |
| **3** | Full Stack Web Developer | `ACTIVE` | Yes | `26` published | `14` published / **`168` draft** | `659` (`45` published, **`614` draft** + `40` archived) | `182` | `0` DB / `6` API blueprints | Exposes all 26 weeks including **`168` draft days** & `614` **draft** concepts |
| **4** | Data Analyst | `ACTIVE` | Yes | `26` published | `182` published | `668` (`43` published, **`625` draft** + `48` archived) | `182` | `0` DB / `6` API blueprints | Exposes all 26 weeks & all `625` **draft** concepts |
| **5** | Forward Deployed Engineer | `AUTHORING_ONLY` | No | `26` authoring_only | `14` authoring_only / `168` draft | `546` (`546` authoring_only + `42` archived) | `182` | `0` DB / `0` API | **BLOCKED (`400`)** on `GET /curriculum/weeks?domain_id=5` & `/days`; visible in Admin Studio |
| **6** | Backend Developer | `COMING_SOON` | No | `26` coming_soon | `182` coming_soon | `546` (`546` coming_soon) | `182` | `0` | **BLOCKED**: `GET /weeks?domain_id=6` -> `200 []`; `change-domain` -> `400` |
| **7** | Data Scientist | `COMING_SOON` | No | `26` coming_soon | `182` coming_soon | `546` (`546` coming_soon) | `182` | `0` | Guarded non-enrollable |
| **8** | AI / ML Engineer | `COMING_SOON` | No | `26` coming_soon | `182` coming_soon | `546` (`546` coming_soon) | `182` | `0` | Guarded non-enrollable |
| **9** | Data Engineer | `COMING_SOON` | No | `26` coming_soon | `182` coming_soon | `546` (`546` coming_soon) | `182` | `0` | Guarded non-enrollable |
| **10** | UI/UX Designer | `COMING_SOON` | No | `26` coming_soon | `182` coming_soon | `546` (`546` coming_soon) | `182` | `0` | Guarded non-enrollable |

---

## 5. Full 26-Week Curriculum Coverage Matrix (Active Domains 1–4)

| Domain & Phase Band | Concept / Week Status (DB vs Exposed) | Learning Objectives & Explanations | Examples & Code | DB Visual Blocks | Practice Tasks (`day_tasks`) | Hints & Quick Checks (`qc`) | Severity & Core Gap |
|---|---|---|---|---|---|---|---|
| **D1 Java `W01–02` (Days 1–14)** | `published` (`14/14` days, `42/42` concepts) | Authentic multi-sentence lessons (`5.9–6.0` avg sentences, `42/42` have `common_mistakes`); `1` concept (`W1D5`) has `4` sentences (`<5`). | Valid Java examples | `0` DB blocks (handled via `WEEKS_1_TO_3_CATALOG` / keyword fallback) | `14` authentic Java tasks, `3` hints each; `W1D1` (`SaaS enterprise`) & `W1D2` (`trading engine bitmasking`) are heavy for true beginners; **`W1D6` teaches `ArrayList` + `Generics` BEFORE `W2D1` OOP Classes**. | `W1D1–D5` have `1` QC/concept (`15` total); **`W1D6–W1D7` + ALL of `W02` (`27` concepts) have `0` Quick Checks!** | **P1** (0 QCs in W2 blocks `completeConcept`; premature Day 6 Collections/enterprise framing) |
| **D1 Java `W03–26` (Days 15–182)** | Weeks/Days `published`; **`504/504` concepts `draft`** (exposed!) | `504/504` start with synthesized `"Technical Overview: <Title>"`, `10.0+` avg sentences, **`0` `common_mistakes`**, **`0` `working_example`**. | Templated `program` blocks | `504/504` mapped (`jvm_memory`, `oop_objects`, etc.) | `168` generic `"Daily Engineering Challenge"` tasks: trivial unrelated syntax drills (e.g., `2x2` int matrix sum on `W6D1 HashMap`; `Integer.MAX_VALUE + 1` on `W22D1 TDD`; single `println` on `W26D1 Hexagonal`). | **`168/168` tasks have `0` hints -> HTTP `400`**. `504/504` QCs use single-stem enterprise template (`"In enterprise Java applications, what is the primary architectural purpose of..."`). | **P0/P1** (Draft exposure, `0` hints = `400` crash, off-topic trivial tasks, giveaway QCs) |
| **D2 Python `W01–02` (Days 1–14)** | `published` (`14/14` days, `42/42` concepts) | Authentic beginner-friendly progression (`6.0` avg sentences, `42/42` `common_mistakes`); `2` concepts have `<5` sentences / `no_ex`. | Valid Python 3.13 examples | `0` DB blocks (uses catalog/semantic fallback; `W2D1` showed `hasVisualizerRendered=false` in `ConceptReader`) | `17` real Python tasks (`3` hints each, `resolve_task_runtime_language` = `python`), includes Prediction + Debug + Transfer tasks on `W1D1`, `W1D2`, `W2D1`. | `W1` has `18` QCs (`15` concepts missing QC across W1D3–W1D7); **ALL `21` `W02` concepts have `0` QCs!** | **P1** (36/42 W1–2 concepts missing QCs -> Task Gate lock bug on `W2D1`) |
| **D2 Python `W03–26` (Days 15–182)** | Weeks `published`; **`168/168` days `draft`**; `1,008` concepts `published` + `24` `draft` (dups in W3–4 -> `54` concepts/wk) | `1,008/1,032` use `"Technical Overview: ..."`, `1,010` lack `common_mistakes`. `PyListObject` concepts duplicated twice in W3–W4. | Templated `program` blocks | `52` W3+ concepts specify unmapped `deployment_pipeline` | **`168/168` (`100%`) W3–26 tasks are broken copy-paste `def solution(values: list[int]) -> dict:` array-stats drills**, while `reference_solution` has unrelated closures/`task_w22d1` claiming `"JVM & Runtime Memory Management"` & conflicting `expected_output`. | `3` hints each; `2,018/2,088` W3–26 QCs (`96.6%`) use repetitive objective/best-practice stems (`only 70` custom in W3). | **P0/P1** (168 draft days leaked; 168 broken mismatched tasks; duplicate W3–4 concepts) |
| **D3 Full Stack `W01–02` (Days 1–14)** | `published` (`14/14` days, `45/45` concepts) | Strong progressive HTML -> CSS Box Model -> Flexbox/Grid -> JS -> DOM -> Async sequence (`5.1–5.5` avg sentences, `45/45` `common_mistakes`). | Valid HTML/CSS/JS code | `0` DB blocks (`W1–2` rely on FE catalog/semantic) | `14` domain-aligned JS tasks (`3` hints each, HTML strings safely rendered via Markdown). | `W1D1–D3` (`12` concepts) have `24` QCs; **`W1D4–D7` + ALL `21` `W02` concepts (`33` total) have `0` QCs!** | **P1** (33/45 W1–2 concepts missing QCs) |
| **D3 Full Stack `W03–26` (Days 15–182)** | Weeks `published`; **`168/168` days `draft`**; **`614/614` concepts `draft`** (all exposed!) | `614/614` start `"Technical Overview: ..."`; `0` `common_mistakes`; **`54` concepts (`18×3`) repeat verbatim weekly review titles/text**. | `program` blocks; `0` `working_example` | **`177` unmapped visualizers** (`react_render:60`, `deployment_pipeline:53`, `api_simulator:35`, `auth_flow:29`) | **`168` W3–26 tasks use `export function solveChallenge()` (CommonJS `SyntaxError`)** vs `runDailyDrill()` ref printing `'Verified: Week X Day Y'`; **`143` have empty `**Everyday Analogy**: / **Real Problem**:` templates**. | `3` hints each; **`1,228/1,228` (`100%`) QCs** use two repetitive template stems with absurd distractors. | **P0/P1** (168 draft days + 614 draft concepts leaked; broken ES export starter vs grader; 143 blank task prompts; unmapped visualizers) |
| **D4 Data Analyst `W01–02` (Days 1–14)** | `published` (`14/14` days, `43/43` concepts) | Clean KPI/Spreadsheet/SQL foundations (`5.3–5.7` avg sentences, `43/43` `common_mistakes`). `W1D7` Capstone -> `W2` NumPy/Pandas. | Mix of Excel formulas, SQL, Python | `0` DB blocks (catalog/semantic fallback) | **`W1D1` requires Python (`def calculate_saas_metrics`) BEFORE Python is taught in `W2D1`!** **`W1D2–D3` (`spreadsheet_analysis`) routes Excel `=IF`/`=XLOOKUP` formulas to Python sandbox (`SyntaxError`)!** | `W1D1` (`4` concepts) has `8` QCs; **`W1D2–D7` + ALL `21` `W02` concepts (`39` total) have `0` QCs!** | **P1** (Day 1 Python before Week 2; Day 2–3 Excel formulas unrunnable in Python sandbox; 39 concepts missing QCs) |
| **D4 Data Analyst `W03–26` (Days 15–182)** | Weeks/Days `published`; **`625/625` concepts `draft`** (exposed!) | `625/625` `"Technical Overview: ..."`; `0` `common_mistakes`; **`69` concepts (`23×3`) repeat verbatim generic weekly review placeholders**; **Weeks 21–23 drift into Predictive ML (`scikit-learn`, Forecasting)**. | `program` blocks; `0` `working_example` | `625/625` mapped (`table_ops`, `sql_stepper`, `stats_calculator`, etc.) | `168` generic `"Implement an end-to-end analytical solution"` tasks: **`110` share copy-pasted Pandas `"Regional Sales Summary"` boilerplate**; SQL `W6D1` ref uses **`::numeric` PostgreSQL cast** incompatible with SQLite sandbox + mismatched column names vs starter! | `2` hints each; **`1,250/1,250` (`100%`) QCs** use identical two-stem template with trivial distractors. | **P1** (625 draft concepts leaked; 110 identical Pandas drills; SQLite/Postgres syntax error; predictive ML scope drift W21–23; 100% template QCs) |

---

## 6. Published / Draft / Missing Content Statistics (All 10 Domains)

| Metric | D1 Java | D2 Python | D3 Full Stack | D4 Data Analyst | D5 FDE (Authoring) | D6–D10 (Each / Sum) |
|---|---:|---:|---:|---:|---:|---:|
| **Weeks (Published / Total)** | `26 / 26` | `26 / 26` | `26 / 26` | `26 / 26` | `0 pub / 26 auth` | `0 / 26` (`130` coming_soon) |
| **Days (Published / Draft / Total)** | `182 / 0 / 182` | `14 / 168 / 182` | `14 / 168 / 182` | `182 / 0 / 182` | `0 / 168 draft + 14 auth` | `0 / 182` coming_soon |
| **Active Concepts (Pub / Draft / Auth)** | `42 / 504 / 0` | `1050 / 24 / 0` | `45 / 614 / 0` | `43 / 625 / 0` | `0 / 0 / 546` | `546` coming_soon each (`2,730`) |
| **Archived Concepts** | `27` | `100` | `40` | `48` | `42` | `0` |
| **Active Concepts `< 5` Sentences** | `1` (`d1_w1d5`) | `2` | `0` | `0` | `0` | `0` |
| **Active Concepts Without Code Example** | `0` | `2` | `0` | `0` | `0` | `0` |
| **Active Concepts Without `common_mistakes`** | `504` (`92.3%`) | `1,010` (`94.0%`) | `614` (`93.2%`) | `625` (`93.6%`) | `504` (`92.3%`) | `546` (`100%`) |
| **Active Concepts Missing Quick Checks** | `27` | `36` | `33` | `39` | `42` | `0` |
| **Templated W3–26 Quick Checks / Total QCs** | `504 / 519` | `2,018 / 2,106` | `1,228 / 1,252` | `1,250 / 1,258` | `504 / 504` | `546 / 546` |
| **Tasks Missing Hints (`task_hints = 0`)** | **`168 / 182`** | `0 / 185` | `0 / 182` | `0 / 182` | `168 / 182` | `182 / 182` |

---

## 7. Beginner-First Quality Assessment

- **Where It Succeeds (`Weeks 1–2` Explanations):** `W1–W2` across D1–D4 feature genuine mental models (`CURATED_PEDAGOGY_REGISTRY` covers `25` foundational concepts; D1–D4 `W1–2` average `5.1–6.0` sentences with `100%` `common_mistakes` blocks), clear `Prepare` environment setup items, and `recap_questions`.
- **Where It Fails Beginners:**
  1. **Java `W1D1–W1D6`:** `D1 W1D1` & `W1D2` frame introductory syntax in *"distributed SaaS enterprise"* and *"real-time trading engine IEEE 754 bitmasking"*, and **`W1D6` introduces `ArrayList`, `Generics`, and `ConcurrentModificationException` before Classes/Objects (`W2D1`)**.
  2. **Data Analyst `W1D1–W1D3`:** Assigns a Python dictionary KPI calculation on **Day 1** before Python is introduced on **Week 2 Day 1**, and uses Excel formulas on **Days 2–3** inside a Python sandbox wrapper.
  3. **Weeks 3–26 Explanations Across D1–D4:** Only **`25 / 2,947` (`0.85%`)** active concepts have multi-tier pedagogy in `pedagogy_registry.py`; the remaining `99.15%` use `SynthesizedSourcePedagogy` / `build_short_lesson_and_go_deeper()` synthesizing `"Technical Overview: ..."` and falling back to generic lines like `"execution runtime caches immutable references"` regardless of whether the topic is Flexbox, SQL, or PyMalloc.

---

## 8. Prerequisite & Difficulty Progression Findings

- **Database Ordering & Difficulty Tags:**
  - `W1–W2` mix `basic` / `intermediate` / `advanced` tags inside foundational days; `W3–W26` stamp uniform week-level labels (`basic` W3–W8 in D1/D4 vs `intermediate` W3–W16 in D2) without checking concept readiness.
  - **Java Prerequisite Inversion:** `d1_w1d6_*` uses OOP `ArrayList<Double>` & `Collections` (`W1D6`) 2 days prior to `OOP Foundations: Classes & Objects` (`W2D1`).
  - **Python Duplicate Injection (`W3–W4`):** Active concepts jump from `42/wk` to `54/wk` in `W3` and `W4` with duplicate `PyListObject` titles (`py_w3d1_*` coexisting with synthesized concepts).
  - **Curriculum Lock / Starting Knowledge Disconnect:** `get_curriculum_weeks_for_student()` sequentially locks from `W1D1` regardless of `Advanced` / `Master` / `BCA Sem 5` / `MCA Sem 3–4` context.

---

## 9. Explanation, Example, Code & Task Quality Findings

- **`168` Broken Python W3–26 Tasks (`D2`):** Starter code (`def solution(values: list[int]) -> dict:`) does not match either `reference_solution` (e.g., `task_w22d1(x)` referencing *"JVM & Runtime Memory Management"* in Python!) or `expected_output` (`{'status': 'SUCCESS', 'valid_items': 3}`) or `verification_criteria` (`'Verified: Week X Day Y'`).
- **`168` Broken Full Stack W3–26 Tasks (`D3`):** `starter_code` exports ES module `export function solveChallenge()` (fails plain Node.js CommonJS execution) while `reference_solution` defines `runDailyDrill()`, `143` task statements contain empty `**Everyday Analogy**: / **Real Problem**:`, and verification expects synthetic `'Verified: Week X Day Y'` stdout.
- **`168` Off-Topic Java W3–26 Tasks (`D1`):** Week 6 HashMap tests nested `int[][] grid = {{10,20},{30,40}}`; Week 22 TDD/JUnit tests `Integer.MAX_VALUE + 1`; Week 26 Hexagonal Architecture only calls `System.out.println`; **all `168` lack hints (`HTTP 400`)**.
- **`168` Generic Data Analyst W3–26 Tasks (`D4`):** `110` share an identical Pandas regional aggregation solution/output unrelated to Seaborn, Power BI, Tableau, Statistics, or Time-Series; SQL `W6D1` mixes PostgreSQL `::numeric` syntax with a SQLite sandbox (`TaskCard` runs SQLite).
- **Project Discrepancy:** `project_templates` table contains `18` synthetic `"Full Stack Capstone System"` rows misassigned under `domain_id=1` and `0` rows for Domains `2–4`; the frontend Catalog works only because [`projects.py`](file:///D:/Opportunity/backend/app/api/projects.py) filters those out and serves `24` hardcoded blueprints from [`project_registry.py`](file:///D:/Opportunity/backend/app/services/project_registry.py) (which are disconnected from `CurriculumUnit` / weekly day completion).

---

## 10. Visual Learning & Rendering Coverage

- `CLIENT_VISUALIZER_REGISTRY` (`visualizers/registry.tsx`) implements **62 registry keys** (Pack A–E), playback controls (Play/Pause, Step Back/Forward, Reset, Speed, Fullscreen, Transcript), keyboard shortcuts (`Space`, `Arrows`, `R`, `F`), and `prefers-reduced-motion` handling via [`VisualizerHost.tsx`](file:///D:/Opportunity/frontend/src/components/curriculum/visualizers/VisualizerHost.tsx).
- **Gap 1 — Unmapped DB Visualizer Keys (`229` active concepts + `1,259` authoring/coming-soon concepts):** Active `D2` (`deployment_pipeline: 52`) and `D3` (`react_render: 60`, `api_simulator: 35`, `auth_flow: 29`, `deployment_pipeline: 53`) reference 5 visualizer IDs absent from BOTH `CLIENT_VISUALIZER_REGISTRY` AND `getNormalizedVisualizerId`. While `resolveVisualizer()` keyword fallbacks rescue topics matching regex words like `react` -> `react_fiber_tree`, concepts without keyword hits fall back to generic `concept_architecture_diagram` or `code_trace`.
- **Gap 2 — Missing Visual Blocks in Week 1–2 (`42–45` per domain):** Non-catalog concepts in `W1–2` lack DB `visual` blocks and fall back on `ConceptReader` (`w2d1_zero_qc_concept_modal` observed `hasVisualizerRendered: false` on `py_v2_w2d1_exceptions` inside the Short Lesson section when no DB `visual` block existed).
- **Gap 3 — `curriculum/day/[weekNum]/[dayNum]/page.tsx` vs `/today`:** Day Runner and `/today` render the visualizer inside `ConceptReader` / `TopicPillarsModal`, not inline on the day overview.

---

## 11. Assessment & Quick-Check Coverage

- **Week 2 Zero-Assessment Dead End (`84` concepts across D1–D4 + `W1` partial):** Every single Week 2 concept across Java (`21`), Python (`21`), Full Stack (`21`), and Data Analyst (`21`)—plus `6` in D1 W1, `15` in D2 W1, `12` in D3 W1, `18` in D4 W1—has **`0` Quick Checks**. In `ConceptReader.tsx` (`L213–260`), `hasPassed = (0 >= 0) = true` shows *"Concept Drill Completed"* on open **without calling `completeConcept()`**, leaving Practice Tasks gated in `CurriculumDayRunnerPage`.
- **Weeks 3–26 Templategate (`5,000 / 5,135` active-domain QCs):** `97.4%` of active-domain Quick Checks beyond Week 2 test two mechanical sentence templates with comical distractors rather than code tracing, debugging, or transfer reasoning.

---

## 12. Understanding / Mastery (CUI) & Spaced Revision Assessment

`understanding_service.py` faithfully implements the 4-vector CUI weights (`Transfer 0.35`, `Debug 0.25`, `Prediction 0.20`, `Retention 0.20`) with explicit `None` preservation (`compute_composite_understanding_index`). However, **curriculum wiring breaks the feedback loop for 3 of 4 active domains**:
1. **No Debug Tasks -> Forever `NOT_STARTED`:** `compute_composite_understanding_index()` requires **both `transfer_score` and `debug_score`** (`L71–72`). Because Java (`D1`), Full Stack (`D3`), and Data Analyst (`D4`) have **zero `day_tasks` with `task_type = 'debug'`** across all 182 days, students completing those domains can never populate `debug_score` via `TaskCard` (`L176–182`), locking `mastery_status` at `"NOT_STARTED"` (`CUI = None`) and **preventing `SpacedReviewItem` auto-scheduling (`L235–253`)**. Only synthetic test records (`36` `VERIFIED_MASTERED` rows) exist in `concept_understanding_records`; `spaced_review_items` has **`0` rows** in `opportunity.db`.
2. **Quick Checks Isolated from `prediction_score` (`curriculum_service.py:968`):** Server-side quick check grading records `attempt_type = "quick_check"` (intentionally isolated), while `ConceptReader` submits `attempt_type = "prediction"` ONLY when a multi-question quick check completes with `>= 2` correct (`missing` on all 1-question W3+ Java days and all 0-question W2 days!).

---

## 13. Student Frontend / API / Database Consistency Findings

1. **`CurriculumDay.status` & `Concept.status` Ignored by Student Queries:** `curriculum_service.py` (`L625–626`, `752–753`, `1712–1713`) filters only `CurriculumWeek.status == "published"`. Thus `168` `draft` days in D2/D3 and `1,767` `draft` concepts across D1–D4 are exposed in student APIs (`/curriculum/weeks`, `/curriculum/days/{w}/{d}`, `/curriculum/today`).
2. **Code Sandbox Availability:** Under `ALLOW_UNSAFE_HOST_EXECUTION=False` without Docker (`da_w1d2_spreadsheet_run` verified on clone), `/run` and `/grade` safely fail closed with `"environment_unavailable"`. Even with Docker, D4 `spreadsheet_analysis` (`=IF(...)`, `=XLOOKUP(...)`) has no Excel formula engine and D4 SQL `::numeric` fails SQLite.
3. **Domain 5 & 6–10 Boundaries Verified Intact:** Domain 5 (`400` on student APIs, `authoring_only` visible in Admin Studio), Domains 6–10 (`200 []` on `/curriculum/weeks`, `400` on domain enrollment).

---

## 14. Critical Defects Summary (With Locations & Evidence)

- [`curriculum_service.py:625-626,752-753,1712-1713`](file:///D:/Opportunity/backend/app/services/curriculum_service.py#L625-L626): Missing `CurriculumDay.status == "published"` & `Concept.status == "published"` filter leaks `draft` Weeks 3–26 (`168` days D2/D3, `1,767` concepts D1–D4) to students.
- [`ConceptReader.tsx:213-217,258-286,962`](file:///D:/Opportunity/frontend/src/components/curriculum/ConceptReader.tsx#L213-L217): When `quick_checks.length === 0` (`84` W2 concepts + W1 partial), `hasPassed` evaluates `true` without calling `completeConcept()`, stranding students with locked Practice Tasks (`w2d1PracticeGated: true`).
- `opportunity.db` `task_hints` & `day_tasks` (`D1 Java` IDs `564..731`): `168/182` tasks have `0` hints (`POST /curriculum/tasks/585/hints/1` returns HTTP `400`) and unrelated trivial drills (`2x2` matrix sum, `Integer.MAX_VALUE + 1`).
- `opportunity.db` `day_tasks` (`D2 Python` IDs `18..185`): `168/185` tasks share broken `def solution(values: list[int]) -> dict:` starter vs mismatched `"JVM"`/`closure` ref solutions and contradictory expected outputs.
- `opportunity.db` `day_tasks` (`D3 Full Stack` IDs `200..367`): `168/182` tasks have CommonJS-breaking `export function solveChallenge()` starter vs `runDailyDrill()` ref + `143` empty `**Everyday Analogy**: / **Real Problem**:` templates.
- `opportunity.db` `day_tasks` (`D4 Data Analyst` IDs `368..549`): `W1D1` teaches/tests Python before Week 2; `W1D2–D3` Excel formulas route to Python sandbox; `110` W3–26 tasks repeat identical Pandas boilerplate; `W6D1` SQL ref uses Postgres `::numeric` in SQLite; `W21–23` drift into predictive ML.
- [`understanding_service.py:70-72`](file:///D:/Opportunity/backend/app/services/understanding_service.py#L70-L72) + [`TaskCard.tsx:176-182`](file:///D:/Opportunity/frontend/src/components/curriculum/TaskCard.tsx#L176-L182): Lack of `debug` tasks in D1, D3, and D4 prevents `debug_score`, keeping `mastery_status = "NOT_STARTED"` and `spaced_review_items = 0`.
- [`curriculum_service.py:1681-1745`](file:///D:/Opportunity/backend/app/services/curriculum_service.py#L1681-L1745) & [`curriculum_splitter_service.py:56-110`](file:///D:/Opportunity/backend/app/services/curriculum_splitter_service.py#L56-L110): `/today` & `/curriculum/weeks` ignore `starting_knowledge` (`Advanced`/`Master` start at `W1D1`, `W18` locked), and `generate_student_path` ignores `current_semester` & `available_study_hours_per_semester`.
- [`visualizers/registry.tsx:930-1080`](file:///D:/Opportunity/frontend/src/components/curriculum/visualizers/registry.tsx#L930-L1080): `5` visualizer IDs used in DB (`deployment_pipeline`, `react_render`, `api_simulator`, `auth_flow`, `html_css_playground`) are absent from `CLIENT_VISUALIZER_REGISTRY` & `getNormalizedVisualizerId`.

---

## 15. Severity-Ranked Findings (`P0`–`P3`)

- **P0 (Student Access / Integrity Risk):**
  1. Student curriculum APIs expose `draft` days (`168` in D2, `168` in D3) and `draft` concepts (`504` D1, `24` D2, `614` D3, `625` D4) because only `CurriculumWeek.status == 'published'` is checked.
  2. `168` D2 Python tasks & `168` D3 Full Stack tasks beyond Day 14 have broken starter-to-grader/reference contracts, while `168` D1 Java tasks crash Hint requests with HTTP `400`.
- **P1 (Blocks Meaningful Learning):**
  3. All `84` Week 2 concepts (`21` per active domain D1–D4) + partial Week 1 concepts lack Quick Checks; `ConceptReader` treats `0/0` as complete without calling `completeConcept()`, deadlocking Day Practice Tasks.
  4. Zero `debug` tasks across D1, D3, and D4 keep `CUI = None` (`NOT_STARTED`) and `spaced_review_items` at `0`.
  5. `5,000 / 5,135` active-domain W3–26 Quick Checks are non-diagnostic two-stem giveaway templates; `2,753` W3–26 concepts lack `common_mistakes` & bespoke explanations (`0.85%` in `CURATED_PEDAGOGY_REGISTRY`).
  6. Data Analyst `W1D1` demands Python before Week 2; `W1D2–D3` Excel formulas cannot run in Python sandbox; `W21–23` drift into scikit-learn/forecasting ML; Java `W1D6` teaches `ArrayList`/Generics before `W2D1` OOP Classes.
  7. `Advanced` / `Master` starting knowledge (`STARTING_LEVEL_OFFSETS`) is ignored by `/today`, `/curriculum`, and `AI_MOCK_MODE=true` plan generation (`always starts W1D1`).
- **P2 (Substantial Academic / UX Weakness):**
  8. `StudentPathSet` ignores `current_semester` & `available_study_hours_per_semester` (e.g., `MCA Sem 4` at `5h/wk` assigned `275h` across 2 sets for 1 semester) and is uncoupled from `/curriculum` week locking.
  9. `229` active D2/D3 concepts specify unmapped DB visualizer keys (`deployment_pipeline`, `react_render`, `api_simulator`, `auth_flow`), and `42–45` `W1–2` concepts per active domain lack DB `visual` blocks.
  10. `18` synthetic D1 rows remain in `project_templates`, and `0` real `D2–D4` templates live in `project_templates` DB (served only via static `project_registry.py`).
  11. `3` Weekly Review concepts per week repeat identically `18` times in D3 (`54` rows) and `23` times in D4 (`69` rows); `12` duplicate `PyListObject` concepts clutter D2 `W3–W4`.
- **P3 (Improvement Opportunity):**
  12. Two early active concepts (`d1_w1d5`, `D2`) fall slightly below 5 sentences; `52/52` legacy DB profiles retain `current_semester = NULL` until re-confirmed; inline `Day` cards could display explicit visualizer/debug badges before modal open.

---

## 16. Proposed Repair Batches, Dependencies & Acceptance Criteria (Requiring Approval)

*Note: Separates **Technical/Rendering/Gating Fixes** (`Batches A, B, F, G`) from **Curriculum Content Authoring** (`Batches C, D, E`). Do NOT implement without explicit approval.*

| Batch | Type | Scope & Exact Work | Dependencies | Acceptance Criteria |
|---|---|---|---|---|
| **R-14 Batch A — Safe Draft Gating & Week-2 Unblock** | Technical | 1) Enforce `CurriculumDay.status == 'published'` & `Concept.status == 'published'` cleanly (ONLY after verifying what happens to D1–D4 `W3–26` visibility—or align status policy per user decision). 2) Fix `ConceptReader.tsx` explicit "Mark Concept Understood" fallback or add W1–2 Quick Checks so `0-QC` days never deadlock. 3) Reconcile `D4 W1D2–D3` `spreadsheet_analysis` evaluation (formula verifier vs Python). | None | Zero unintended `draft` leaks; zero deadlocked `W2` concepts; Data Analyst Days 1–3 complete cleanly in sandbox/evaluator. |
| **R-14 Batch B — Technical Rendering, Hints & CUI/Spaced-Review Wiring** | Technical | 1) Add missing visualizer aliases (`deployment_pipeline -> cicd_pipeline`, `react_render -> react_fiber_tree`, `api_simulator -> http_request_response`, `auth_flow -> jwt_auth_flow`) in `registry.tsx` + pack coverage. 2) Ensure `TaskCard` handles `0`-hint tasks gracefully while authoring populates hints, AND add `debug` assessment signal pathway (e.g., per-day debug task or ConceptReader debug drill) so CUI computes non-null `debug_score` & auto-schedules `SpacedReviewItem` across D1–D4. | None | Zero unmapped visualizer keys across D1–D4; completing any day's learn+debug+transfer populates `ConceptUnderstandingRecord` & schedules `SpacedReviewItem`. |
| **R-14 Batch C — Weeks 1–2 Pedagogical & Sequence Alignment (D1 & D4)** | Content | 1) Java `W1`: tone down Day 1–2 enterprise jargon, reorder/bridge `W1D6` `ArrayList`/Generics after `W2D1` OOP Classes, expand `d1_w1d5` to `>=5` sentences, add `W1D6–W2` Quick Checks (`2–3` diagnostic QCs per concept). 2) Data Analyst `W1–2`: remove Day 1 Python dependency before Week 2, align `W1D1–D3` to spreadsheet/metric tasks, add `W2` Quick Checks (`2–3` per concept), audit `W21–23` to descriptive/diagnostic scope. | Batch A | Every W1–2 concept in D1–D4 has `>=5` sentences, `>=2` non-trivial QCs, and verified prerequisite order. |
| **R-14 Batch D — Weeks 3–26 Authentic Authoring Phase 1 (Python D2 & Full Stack D3)** | Content Authoring | Replace `168` broken Python array-stats boilerplate tasks/refs, remove duplicate W3–4 concepts (`54 -> 42/wk`), replace `168` broken Full Stack `export function` tasks + `143` blank prompts + `54` copied review concepts, replace `"Technical Overview"` shells & `100%` template QCs with authentic code-execution/prediction/debug QCs & `common_mistakes`. Review & publish in controlled 4-week milestones. | Batches A, B | 100% W3–26 tasks execute cleanly with matching reference solutions & hints; zero `"Technical Overview"` / blank prompts / giveaway QCs. |
| **R-14 Batch E — Weeks 3–26 Authentic Authoring Phase 2 (Java D1 & Data Analyst D4) & Project DB Sync** | Content Authoring | Replace `168` off-topic Java tasks + add `504` `task_hints`; replace `110` copy-paste Data Analyst Pandas drills, fix Postgres `::numeric` SQLite incompatibility, replace `69` repeated reviews + template QCs, archive `18` synthetic `D1` DB project rows & sync `24` authoritative `project_registry` projects into DB/curriculum links. | Batches A, B | All Java & Data Analyst W3–26 tasks pass sandbox against reference solutions with 3 progressive Socratic hints; `project_templates` aligned 1:1 across D1–D4. |
| **R-14 Batch F — Starting-Knowledge & Semester-Aware Pacing Unification** | Technical | Wire `starting_knowledge` (`Beginner`->W1, `Intermediate`->W5/10, `Advanced`/`Master`->W18) + `current_semester` + `weekly_study_hours`/`usable_weeks_per_semester` consistently into `get_todays_drill_summary()`, `get_curriculum_weeks_for_student()` unlock baseline, `curriculum_splitter_service` (`remaining_semesters` cap), and `mock_generator` / `plan_service`. | Batches C–E (so Week 10/18 content is authentic & published!) | BCA Sem 5 `Advanced` and MCA Sem 4 `Master` students land on calibrated starting weeks/sets with realistic semester hour budgets. |

---

## 17. Work Requiring Explicit Future Approval

- Publishing or unpublishing any `curriculum_weeks`, `curriculum_days`, or `concepts` (`draft` vs `published` policy decision for Weeks 3–26 while authoring progresses).
- Modifying or reordering live database `day_tasks`, `task_hints`, `quick_check_questions`, `concepts`, or archiving the `18` synthetic `project_templates` rows & `12` duplicate `W3–4` Python concepts.
- Enabling Docker sandbox or installing any execution dependencies in production (Docker was unavailable in host clone check; `ALLOW_UNSAFE_HOST_EXECUTION` remains `False`).
- Re-scoping Data Analyst Weeks 21–23 away from scikit-learn/forecasting ML toward descriptive/diagnostic BI & statistical inference.

---

## 18. Safety, Integrity & Isolation Confirmation

- **Live Main DB (`D:\Opportunity\backend\opportunity.db`):**
  - Size before & after audit: **`88,674,304` bytes**
  - SHA-256 before & after audit: **`1666E14B3801738A4B16A8C7ADC3FCB8C259F0A60C6291B4FAACFFDC27C1F970`** (`db_unchanged = true`)
- **Git Branch & Working Tree:** `integration/phase1-phase2-mastery` @ `02fa0a1ec81c4631443a82fbafc91ead3b843f70` (`113` modified, `96` untracked — zero resets, cleans, commits, or source modifications performed in `R-14`).
- **Pilot Services Isolation:** `D:\Opportunity-Pilot` untouched; Pilot backend (`8001`) and frontend (`3001`) confirmed running undisturbed (`Ports: {8000: False, 3000: False, 8001: True, 3001: True}`).
- **Test Results & Limitations:** Clone verification script (`r14_clone_student_verify.py`) executed with `AI_MOCK_MODE=true`, `ALLOW_UNSAFE_HOST_EXECUTION=False`, `0` console/page errors; note that live code execution returned `environment_unavailable` cleanly because Docker is absent on host, and full-plan quality under live Gemini was not tested per zero-paid-AI rules. No R-14 code/content repairs have been started.
