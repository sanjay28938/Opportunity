# OpportunityAI — Phase 1: Complete Curriculum Inventory & Verification Report

> **Audit Date:** November 20, 2026  
> **Execution Phase:** Phase 1 Only (Curriculum Inventory & Verification)  
> **Target Pilot:** 14-Day Controlled College Pilot across 5 Confirmed Domains  
> **Scope Boundaries:** Inspection and verification only. Strictly zero modifications to source code, database records, curriculum seed files, visualizer TSX files, or domain registries.  
> **Audited Assets:** Database (`opportunity.db`), Backend API Routers (`/curriculum`), Services (`curriculum_service.py`, `code_runner_service.py`, `profile_service.py`), Frontend Runner (`/curriculum/day/[weekNum]/[dayNum]`, `ConceptReader.tsx`, `VisualizerHost.tsx`, `registry.tsx`), 39 Visualizer TSX components.  

---

## 1. Executive Summary & Core Metrics

### 1.1 Formal Pilot Readiness Verdict

> [!CAUTION]
> **OVERALL VERDICT: NOT READY FOR CONTROLLED COLLEGE PILOT (CRITICAL BLOCKERS IDENTIFIED)**  
> While OpportunityAI possesses a sophisticated application framework (Next.js 14 day runner, multi-tier concept reader, progressive task hints, and sandboxed execution architecture), **the educational content and assessment data currently stored in the database fail basic pilot quality standards and cannot be delivered to college students in their current state.**

### 1.2 Five Critical Blockers Demanding Remediation Before Launch

1. **Catastrophic Correct Option Index Bias (100% Option A Bias in 4 Domains):**  
   In 4 out of the 5 domains (**Java Developer, Full Stack Web Developer, Data Analyst, and Forward Deployed Engineer**), **100.0% of all existing quick check questions across all 14 days have `correct_option_index == 0` (Option A)**. In Python Developer, 72.4% of questions have Option A as the correct answer. This is an artifact of synthetic seeding without answer randomization. A student who blindly selects Option A on every question achieves a 100% perfect score.

2. **Severe Assessment Quantity Deficit Across Core Domains:**  
   - Target per domain: 150 MCQs (10/day for standard days, 15/day for milestone Days 7 & 14). Total target: 750 MCQs.  
   - Current database reality: Java Developer has only **42 MCQs** (exactly 3 per day, deficit of 108). Forward Deployed Engineer has only **42 MCQs** (exactly 3 per day, deficit of 108). Full Stack Web Developer has only **104 MCQs** (6–8 per day, deficit of 46). Data Analyst has only **104 MCQs** (6–8 per day, deficit of 46). Net deficit across the 4 domains: **308 MCQs**.

3. **Forward Deployed Engineer (FDE) Track is Unauthored and Actively Blocked by the API:**  
   All 14 days of FDE in the database consist of synthetic template duplications with character encoding corruption (e.g. `Customer Discovery...  Foundations & Structural Architecture`). Furthermore, `backend/app/api/curriculum.py` explicitly invokes `is_domain_in_authoring()` for FDE, returning an **HTTP 400 Bad Request exception** (`The Forward Deployed Engineer curriculum is currently in authoring...`) whenever a student enrolled in FDE accesses weeks or daily lessons.

4. **Severe Scope Truncation in Core Domains:**  
   - **Java Developer:** Completely omits Object-Oriented Programming (Classes, Inheritance, Polymorphism, Interfaces, Abstract Classes), Exception Handling, and the Java Collections Framework (`ArrayList`, `HashMap`). The entire 14-day curriculum is limited to procedural syntax, arrays, and string manipulation. Furthermore, starter code and reference solutions in `day_tasks` are identical.
   - **Full Stack Web Developer:** Completely omits JavaScript, the DOM, Event Listeners, Fetch/Async APIs, Backend Integration, and Databases. The entire 14-day track covers only static HTML and CSS.
   - **Data Analyst:** Completely omits SQL, Python, Pandas, NumPy, and Statistical Exploratory Data Analysis. The entire 14 days consist of theoretical concepts (Week 1) and spreadsheet formulas (Week 2).
   - **Python Developer:** Excessively focused on procedural syntax (numbers, strings, loops, functions), completely omitting Collections (`dict`, `set`), Comprehensions, File I/O, OOP, Exceptions, and APIs.

5. **Docker Sandbox Execution Hard Dependency for Java:**  
   In `backend/app/services/code_runner_service.py`, Java code execution strictly mandates Docker container isolation. If Docker is unavailable on the host machine (a common condition in college computer labs or student laptops), Java execution immediately errors with `environment_unavailable`, blocking student practice.

---

### 1.3 Core Inventory Metrics

| Metric | Target Requirement | Current Database Reality | Verified Status | Delivery Impact |
| :--- | :--- | :--- | :--- | :--- |
| **Total Pilot Tracks** | 5 Domains | 5 in DB (out of 10 system domains) | Partial (1 Blocked) | 4 tracks accessible, FDE blocked with HTTP 400 |
| **Total Daily Modules** | 70 Days (14 days × 5 domains) | 70 Days in DB | Complete (Structure) | 56 accessible, 14 blocked |
| **Total Concept Lessons** | 280–350 concepts (4–5/day) | 294 concepts in DB | Met quantitatively | Python (106), Full Stack (52), DA (52), Java (42), FDE (42) |
| **Practical Tasks / Drills** | 70 tasks (1/day minimum) | 73 tasks in DB | Defective Quality | Java & FDE starter code is identical to reference solution |
| **Quick Check MCQs** | 750 MCQs (150/domain; 10/day, 15/day for Days 7 & 14) | 538 MCQs in DB | Deficit (212 net missing) | Java (42), FDE (42), FS (104), DA (104), Py (246). 4 domains have 100% Option A bias. |
| **Interactive Visualizers** | 14–20 core interactive models | 39 TSX components on disk | Available on disk | No genuine WebGL 3D; all are 2D/2.5D/SVG steppers. Visualizer dynamic DB binding is missing. |
| **End-of-Day Reflections** | 70 daily reflection prompts | Schema present | Active | Functional via `curriculum_service.save_student_reflection` |

---
## 2. Five Domain-Wise Readiness Reports

### 2.1 Domain 1: Python Developer (`domain_id: 2`)

- **Database Summary:** 14 Days, 106 Concepts, 17 Tasks, 246 Quick Check MCQs (Week 1: 126, Week 2: 120).
- **Current Readiness Status:** **Partially Complete / Scope Deficit**
- **Pedagogical Structure:**
  - Week 1 (Days 1–7): CPython Runtime, Variables & Dynamic Memory, Numeric Types, Boolean Logic, String Interning, String Formatting, CLI Script Architecture.
  - Week 2 (Days 8–14): Conditional Branching & Match-Case, While Loops, For Loops & range(), Loop Control (break/continue/else), Function Definitions, Default Parameter Traps, Interactive Console Simulation.
- **Critical Pedagogical Findings:**
  1. **Over-Indexing on Procedural Basics:** The curriculum dedicates 14 full days to elementary syntax, strings, loops, and functions. While beginner-friendly, it omits core developer skills essential for industry readiness.
  2. **Complete Absence of Collections:** Dictionaries (`dict`), Sets (`set`), Tuples (`tuple`), and List/Dict Comprehensions are completely missing from the 14-day syllabus.
  3. **Zero Coverage of Essential Industry Topics:** Exception Handling (`try`/`except`/`finally`), File I/O (`with open(...)`), Object-Oriented Programming (Classes, Methods, Dunder Methods), Packages/Virtual Environments, and HTTP API integration are completely omitted.
  4. **Assessment Volume & Bias:** 246 MCQs in DB (15–27 per day). While volume is high, Option A bias is 72.4% (178 out of 246 questions).
- **Tasks & Sandbox Readiness:** Tasks are well-structured with varied types (`predict_output`, `debug`, `write_code`, `mini_build`). Sandbox execution works on host via subprocess when `ALLOW_UNSAFE_HOST_EXECUTION` is enabled.

### 2.2 Domain 2: Java Developer (`domain_id: 1`)

- **Database Summary:** 14 Days, 42 Concepts, 14 Tasks, 42 Quick Check MCQs (Week 1: 21, Week 2: 21).
- **Current Readiness Status:** **Incomplete / Heavy Template Artifacts**
- **Pedagogical Structure:**
  - Week 1 (Days 1–7): JDK/JRE/JVM Architecture, Primitive Types & Bit Widths, Operators & Precedence, Type Casting, Packages & JARs, Currency Converter CLI, Weekly Synthesis.
  - Week 2 (Days 8–14): Conditional Statements, Switch Expressions, Iteration Loops, Arrays, String Immutability & Pool, Log File Parser, Weekly Synthesis.
- **Critical Pedagogical Findings:**
  1. **OOP Completely Omitted in a Java Curriculum:** Java is fundamentally an object-oriented language, yet in 14 days there is zero instruction on Classes, Objects, Constructors, Encapsulation, Inheritance, Polymorphism, Abstract Classes, or Interfaces.
  2. **Collections & Exceptions Missing:** No coverage of `ArrayList`, `HashMap`, `HashSet`, or `try`/`catch`/`throw` exception handling.
  3. **Trivial Concept Volume:** Exactly 3 concepts per day across all 14 days, lacking depth and practical nuances.
  4. **Identical Starter Code & Solutions:** For all 14 tasks in `day_tasks`, `starter_code` and `reference_solution` are identical in byte length and character content. Students are provided the solution directly in the editor.
  5. **100% Option A MCQ Bias:** Exactly 3 MCQs/day across all 14 days (42 total vs 150 target). 100.0% of all questions (42 of 42) have Option A as the correct answer.
  6. **Docker Sandbox Hard Dependency:** Java execution fails unless Docker is actively running on the host machine.

### 2.3 Domain 3: Full Stack Web Developer (`domain_id: 3`)

- **Database Summary:** 14 Days, 52 Concepts, 14 Tasks, 104 Quick Check MCQs (Week 1: 52, Week 2: 52).
- **Current Readiness Status:** **Incomplete / Scope Misalignment**
- **Pedagogical Structure:**
  - Week 1 (Days 1–7): Web Architecture & DevTools, HTML Structure, Lists/Tables/Forms, Semantic HTML, Git/GitHub, Personal Profile Site, Revision.
  - Week 2 (Days 8–14): CSS Selectors & Cascade, Box Model & Typography, Flexbox, CSS Grid, Responsive Design & Media Queries, Responsive Landing Page, Revision.
- **Critical Pedagogical Findings:**
  1. **100% Static HTML/CSS — Zero Programming:** A 'Full Stack Web Developer' pilot that teaches 0 days of JavaScript, 0 DOM manipulation, 0 event handling, 0 asynchronous programming, 0 backend APIs, and 0 database persistence.
  2. **Severe False Advertising for Students:** College students enrolling in Full Stack expecting to build dynamic web applications will only learn static markup and styling.
  3. **100% Option A MCQ Bias:** Exactly 6–8 MCQs/day across all 14 days (104 total vs 150 target). 100.0% of all questions (104 of 104) have Option A as the correct answer.

### 2.4 Domain 4: Data Analyst (`domain_id: 4`)

- **Database Summary:** 14 Days, 52 Concepts, 14 Tasks, 104 Quick Check MCQs (Week 1: 52, Week 2: 52).
- **Current Readiness Status:** **Incomplete / Methodological Scope Deficit**
- **Pedagogical Structure:**
  - Week 1 (Days 1–7): What is Data Analysis, Four Paradigms, 6-Stage Lifecycle, Data Types & Taxonomies, Problem Formulation & KPIs, Analytical Problem Decomposition Mini-Project, Weekly Recap.
  - Week 2 (Days 8–14): Spreadsheet Architecture & Cell References, Logical/Conditional Formulas, Lookup & Reference (VLOOKUP/XLOOKUP), Text Manipulation, Date/Time Functions, Multi-Table Sales Inventory Mini-Project, Speed Drills.
- **Critical Pedagogical Findings:**
  1. **Zero SQL and Zero Python/Pandas:** The industry standard Data Analyst toolkit requires SQL querying and basic Python/Pandas analysis. This curriculum contains zero SQL and zero Python.
  2. **Excessive Abstract Theory in Week 1:** 7 days of high-level philosophical lifecycle and taxonomy discussions without hands-on data manipulation.
  3. **Formula-Only Week 2:** Week 2 focuses exclusively on spreadsheet formulas without tabular analytics or dashboard visualization.
  4. **100% Option A MCQ Bias:** Exactly 6–8 MCQs/day across all 14 days (104 total vs 150 target). 100.0% of all questions (104 of 104) have Option A as the correct answer.

### 2.5 Domain 5: Forward Deployed Engineer (`domain_id: 5`)

- **Database Summary:** 14 Days, 42 Concepts, 14 Tasks, 42 Quick Check MCQs (Week 1: 21, Week 2: 21).
- **Current Readiness Status:** **Blocked / Unauthored Synthetic Stubs**
- **Pedagogical Structure:**
  - Week 1 (Days 1–7): All 7 days share the identical placeholder title: `Customer Discovery, Workflow Analysis & Problem Decomposition`.
  - Week 2 (Days 8–14): All 7 days share the identical placeholder title: `Python Automation & API Scripting for Enterprise Systems`.
- **Critical Pedagogical Findings:**
  1. **100% Synthetic Placeholder Duplication:** Concepts, tasks, and questions are automated template clones with corrupted unicode strings (e.g., ` Foundations & Structural Architecture`).
  2. **Actively Blocked in Backend API:** `backend/app/services/profile_service.py` defines `is_domain_in_authoring()` which matches 'Forward Deployed Engineer' and 'FDE'. In `backend/app/api/curriculum.py`, attempting to load weeks or daily lessons throws HTTP 400 Bad Request.
  3. **Identical Starter Code & Solutions:** Tasks have generic placeholder text where starter code and solution are identical.
  4. **100% Option A MCQ Bias:** Exactly 3 MCQs/day across all 14 days (42 total vs 150 target). 100.0% of all questions (42 of 42) have Option A as the correct answer.

---
## 3. Complete 70-Day Module Inventory Table

The following table documents all 70 daily curriculum modules currently stored in `opportunity.db` across the five pilot domains.

| Domain | Day | Day Title | Concepts | Tasks | MCQs (DB) | Visualizer Assigned | Educational Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Python Developer | Day 1 | Python Runtime Environment & CPython Virtual Machine | 9 | 2 | 21 | `code_trace, memory_model, thread_timeline` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 2 | Variables, Dynamic Memory & Object References | 8 | 2 | 18 | `code_trace, string_slicing, variable_reference_memory` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 3 | Numeric Types & Arbitrary Precision Arithmetic | 7 | 1 | 15 | `code_trace, control_flow` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 4 | Boolean Logic, Truth Value Testing & Short-Circuiting | 7 | 1 | 15 | `code_trace, loop_iteration` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 5 | String Interning, Unicode & Immutability | 7 | 1 | 15 | `call_stack, code_trace, variable_reference_memory` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 6 | Formatted Strings & String Interpolation Performance | 7 | 1 | 15 | `code_trace` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 7 | Weekly Consolidation & CLI Script Architecture | 7 | 1 | 27 | `code_trace` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 8 | Conditional Branching & Match-Case Pattern Matching | 8 | 2 | 18 | `code_trace` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 9 | While Loops, Invariants & Sentinel Values | 8 | 1 | 18 | `code_trace, oop_objects` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 10 | For Loops, range() Mechanics & Sequence Traversal | 8 | 1 | 18 | `code_trace, oop_objects` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 11 | Loop Control Statements: break, continue & else | 8 | 1 | 18 | `code_trace, oop_objects` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 12 | Function Definitions, Parameters & Return Values | 8 | 1 | 18 | `array_memory_layout, code_trace, oop_objects` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 13 | Default Parameter Traps & Mutable Defaults | 7 | 1 | 15 | `sql_joins` | Partially Complete (Option Bias / Scope Deficit) |
| Python Developer | Day 14 | Weekly Consolidation: Interactive Console Simulator | 7 | 1 | 15 | `code_trace` | Partially Complete (Option Bias / Scope Deficit) |
| Java Developer | Day 1 | JDK, JRE, JVM Architecture & First Program | 3 | 1 | 3 | `jvm_memory` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 2 | Primitive Data Types, Memory Sizes & Bit Widths | 3 | 1 | 3 | `jvm_memory` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 3 | Java Operators, Precedence & Expressions | 3 | 1 | 3 | `code_trace` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 4 | Type Conversion, Casting & Primitive Wrappers | 3 | 1 | 3 | `code_trace, oop_objects` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 5 | Packages, Classpath Mechanics & JAR Packaging | 3 | 1 | 3 | `jvm_memory, oop_objects` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 6 | Mini-Project: Interactive Terminal Currency Converter & Tax Calculator | 3 | 1 | 3 | `code_trace` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 7 | Weekly Synthesis, Code Review & Type Invariants Assessment | 3 | 1 | 3 | `code_trace, http_request_response, jvm_memory` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 8 | Conditional Statements & Branching Logic | 3 | 1 | 3 | `code_trace` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 9 | Switch Statements & Modern Switch Expressions | 3 | 1 | 3 | `code_trace, oop_objects, thread_timeline` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 10 | Iteration Loops: While, Do-While & For Loops | 3 | 1 | 3 | `oop_objects` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 11 | Single-Dimensional and Multidimensional Arrays | 3 | 1 | 3 | `array_memory_layout, jvm_memory` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 12 | String Immutability & String Constant Pool | 3 | 1 | 3 | `code_trace, jvm_memory` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 13 | Mini-Project: High-Performance Log File Parser & Metric Aggregator | 3 | 1 | 3 | `array_memory_layout, code_trace, http_request_response` | Incomplete (Option Bias / No OOP / Deficit) |
| Java Developer | Day 14 | Weekly Synthesis, Code Review & Control Flow Assessment | 3 | 1 | 3 | `code_trace, jvm_memory, oop_objects` | Incomplete (Option Bias / No OOP / Deficit) |
| Full Stack Web Developer | Day 1 | Day 1: How the web works and your tools | 4 | 1 | 8 | `dom_tree, http_request_response` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 2 | Day 2: HTML structure and text | 4 | 1 | 8 | `dom_tree` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 3 | Day 3: Lists, tables and forms | 4 | 1 | 8 | `loop_execution_flow` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 4 | Day 4: Semantic HTML and accessibility | 4 | 1 | 8 | `dom_tree` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 5 | Day 5: Git and GitHub basics | 4 | 1 | 8 | `control_flow` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 6 | Day 6: Mini-project: personal profile site | 3 | 1 | 6 | `dom_tree` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 7 | Day 7: Revision and recap | 3 | 1 | 6 | `loop_execution_flow` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 8 | Day 8: Selectors and the cascade | 4 | 1 | 8 | `css_box_model` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 9 | Day 9: Box model, units, colors and typography | 4 | 1 | 8 | `css_box_model` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 10 | Day 10: Flexbox | 4 | 1 | 8 | `css_box_model` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 11 | Day 11: CSS Grid | 4 | 1 | 8 | `css_box_model` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 12 | Day 12: Responsive design and media queries | 4 | 1 | 8 | `variable_reference_memory` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 13 | Day 13: Mini-project: responsive landing page | 3 | 1 | 6 | `css_box_model` | Incomplete (Option Bias / 100% HTML-CSS) |
| Full Stack Web Developer | Day 14 | Day 14: Revision and recap | 3 | 1 | 6 | `css_box_model` | Incomplete (Option Bias / 100% HTML-CSS) |
| Data Analyst | Day 1 | What is Data Analysis & Role Distinctions | 4 | 1 | 8 | `table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 2 | The Four Paradigms of Analytics | 4 | 1 | 8 | `table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 3 | The 6-Stage End-to-End Data Lifecycle | 4 | 1 | 8 | `table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 4 | Data Types, Taxonomies & Structures | 4 | 1 | 8 | `table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 5 | Analytical Problem Formulation & Business KPIs | 4 | 1 | 8 | `table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 6 | Mini-Project: Analytical Problem Decomposition Case Study | 3 | 1 | 6 | `stats_calculator, table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 7 | Weekly Recap & Knowledge Consolidation | 3 | 1 | 6 | `table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 8 | Spreadsheet Architecture & Cell References | 4 | 1 | 8 | `excel_grid` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 9 | Logical & Conditional Formulas | 4 | 1 | 8 | `table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 10 | Lookup & Reference: VLOOKUP to XLOOKUP | 4 | 1 | 8 | `database_b_tree, excel_grid` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 11 | Text Manipulation & Sanitization Functions | 4 | 1 | 8 | `sql_joins, table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 12 | Date & Time Functions for Period Analysis | 4 | 1 | 8 | `table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 13 | Mini-Project: Automated Multi-Table Sales Invoice Auditor | 3 | 1 | 6 | `table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Data Analyst | Day 14 | Weekly Recap & Formula Speed Drills | 3 | 1 | 6 | `table_ops` | Incomplete (Option Bias / No SQL-Python) |
| Forward Deployed Engineer | Day 1 | Customer Discovery, Workflow Analysis & Problem Decomposition — Foundations & Structural Architecture | 3 | 1 | 3 | `http_request_response` | Missing / Unauthored |
| Forward Deployed Engineer | Day 2 | Customer Discovery, Workflow Analysis & Problem Decomposition — Protocol & Data Transformation Models | 3 | 1 | 3 | `http_request_response` | Missing / Unauthored |
| Forward Deployed Engineer | Day 3 | Customer Discovery, Workflow Analysis & Problem Decomposition — Core Engine Mechanics & Pipeline Execution | 3 | 1 | 3 | `http_request_response` | Missing / Unauthored |
| Forward Deployed Engineer | Day 4 | Customer Discovery, Workflow Analysis & Problem Decomposition — Defensive Validation, Edge Cases & Error Recovery | 3 | 1 | 3 | `http_request_response` | Missing / Unauthored |
| Forward Deployed Engineer | Day 5 | Customer Discovery, Workflow Analysis & Problem Decomposition — Performance Tuning, Caching & Resource Management | 3 | 1 | 3 | `http_request_response` | Missing / Unauthored |
| Forward Deployed Engineer | Day 6 | Customer Discovery, Workflow Analysis & Problem Decomposition — Hands-On Modular Integration Build | 3 | 1 | 3 | `http_request_response` | Missing / Unauthored |
| Forward Deployed Engineer | Day 7 | Customer Discovery, Workflow Analysis & Problem Decomposition — Production Telemetry, Invariants & Architecture Review | 3 | 1 | 3 | `http_request_response` | Missing / Unauthored |
| Forward Deployed Engineer | Day 8 | Python Automation & API Scripting for Enterprise Systems — Foundations & Structural Architecture | 3 | 1 | 3 | `code_trace` | Missing / Unauthored |
| Forward Deployed Engineer | Day 9 | Python Automation & API Scripting for Enterprise Systems — Protocol & Data Transformation Models | 3 | 1 | 3 | `code_trace` | Missing / Unauthored |
| Forward Deployed Engineer | Day 10 | Python Automation & API Scripting for Enterprise Systems — Core Engine Mechanics & Pipeline Execution | 3 | 1 | 3 | `code_trace` | Missing / Unauthored |
| Forward Deployed Engineer | Day 11 | Python Automation & API Scripting for Enterprise Systems — Defensive Validation, Edge Cases & Error Recovery | 3 | 1 | 3 | `code_trace` | Missing / Unauthored |
| Forward Deployed Engineer | Day 12 | Python Automation & API Scripting for Enterprise Systems — Performance Tuning, Caching & Resource Management | 3 | 1 | 3 | `code_trace` | Missing / Unauthored |
| Forward Deployed Engineer | Day 13 | Python Automation & API Scripting for Enterprise Systems — Hands-On Modular Integration Build | 3 | 1 | 3 | `code_trace` | Missing / Unauthored |
| Forward Deployed Engineer | Day 14 | Python Automation & API Scripting for Enterprise Systems — Production Telemetry, Invariants & Architecture Review | 3 | 1 | 3 | `code_trace` | Missing / Unauthored |

---
## 4. Detailed Educational Quality Assessment for All 70 Modules

### 4.1 Assessment Criteria & Rubric
Every module was evaluated against 6 core educational criteria:
1. **Conceptual Depth & Accuracy:** Thoroughness of explanation, clarity of mental models, and technical correctness.
2. **Beginner Friendliness:** Smooth learning progression, avoidance of unexplained jargon, and clear scaffolding.
3. **Practical Code Examples:** Presence of realistic, annotated code snippets illustrating the concept.
4. **Actionable Tasks & Sandboxing:** Relevance of the daily engineering drill, presence of starter code, automated verification criteria, and distinct reference solutions.
5. **Assessment Quality:** Rigor of Quick Check MCQs, distractor plausibility, explanatory feedback for all choices, and balanced answer distributions.
6. **Visual & Architectural Anchors:** Integration of interactive visualizers, state steppers, or memory diagrams.

### 4.2 Quality Classifications Summary
- **Complete (0 / 70 modules - 0%):** Zero modules meet all production pilot criteria due to severe Option A bias, missing essential topics, or deficient MCQ volume.
- **Partially Complete (14 / 70 modules - 20%):** Python Developer (Days 1–14). Well-written procedural explanations and working tasks, but lacks advanced data structures (collections, comprehensions, OOP, exceptions, APIs) and suffers from 72.4% Option A bias.
- **Incomplete / Requires Structural Remediation (42 / 70 modules - 60%):**
  - Java Developer (Days 1–14): Missing OOP, collections, exceptions; identical task starter/solution; 3 MCQs/day deficit; 100% Option A bias.
  - Full Stack Web Developer (Days 1–14): 100% HTML/CSS, zero JavaScript/backend; 6–8 MCQs/day deficit; 100% Option A bias.
  - Data Analyst (Days 1–14): Zero SQL/Python; Week 1 pure theory; 6–8 MCQs/day deficit; 100% Option A bias.
- **Missing / Unauthored (14 / 70 modules - 20%):** Forward Deployed Engineer (Days 1–14). Synthetic stubs, duplicated titles, blocked by backend API.

---
## 5. MCQ Inventory & Exact Domain-Wise Counts

### 5.1 Target vs Actual Inventory Matrix

| Domain | Target Total | DB Total (W1 + W2) | Week 1 MCQs (Days 1–7) | Week 2 MCQs (Days 8–14) | Option A Bias (%) | Deficit to Target |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Python Developer** | 150 | 246 | 126 | 120 | 72.4% | +96 (Volume excess) / Rebalance needed |
| **Java Developer** | 150 | 42 | 21 | 21 | **100.0%** | -108 |
| **Full Stack Web Developer** | 150 | 104 | 52 | 52 | **100.0%** | -46 |
| **Data Analyst** | 150 | 104 | 52 | 52 | **100.0%** | -46 |
| **Forward Deployed Engineer** | 150 | 42 | 21 | 21 | **100.0%** | -108 |
| **TOTALS** | **750** | **538** | **272** | **266** | **83.1% avg** | **-308 gross deficit across 4 domains** |

### 5.2 The 100% Option A Bias Discovery
Analysis of the `correct_option_index` field across the 538 questions in `quick_check_questions` revealed:
- **Java Developer:** 42 out of 42 questions (100.0%) have `correct_option_index = 0`.
- **Full Stack Web Developer:** 104 out of 104 questions (100.0%) have `correct_option_index = 0`.
- **Data Analyst:** 104 out of 104 questions (100.0%) have `correct_option_index = 0`.
- **Forward Deployed Engineer:** 42 out of 42 questions (100.0%) have `correct_option_index = 0`.
- **Python Developer:** 178 out of 246 questions (72.4%) have `correct_option_index = 0`.

> [!IMPORTANT]
> **Pedagogical Integrity Impact:** In Java, Full Stack, Data Analyst, and FDE, **every single question in the entire 14 days has Option A as the correct answer**. Any student who selects Option A blindly achieves a 100% score without reading the question.

### 5.3 Reconciled Authoring Workload for Phase 2
- Standard Days (12 days × 10 MCQs = 120 MCQs per domain).
- Milestone Days (Days 7 & 14 × 15 MCQs = 30 MCQs per domain).
- Target per domain = 150 MCQs. Total for 5 domains = **750 MCQs**.
- Authoring Workload Calculation:
  - Retained & Upgraded (after option shuffling, distractor rewriting, and alignment): 150 MCQs.
  - Newly Authored (to resolve deficits in Java, Full Stack, Data Analyst, FDE, and align with new syllabus): **600 MCQs**.
  - Total Verified Pilot Assessment Pool: **750 MCQs**.

---
## 6. Visualizer Inventory & Integration Status

### 6.1 Inspection of Visualizer Components on Disk
A total of 39 TypeScript React (`.tsx`) visualizer files were inspected in `frontend/src/components/curriculum/visualizers/` across five modular packs:

1. **Pack A — Core Programming Constructs (8 components):**
   - `ArrayMemoryLayoutVisualizer.tsx`: Contiguous memory blocks, indexing, and pointer arithmetic.
   - `CodeTraceVisualizer.tsx`: Step-by-step code line tracer with local variable watch.
   - `ControlFlowVisualizer.tsx`: Branching conditionals and truth evaluation flow.
   - `ExecutionCallStackVisualizer.tsx`: Function frames, local scope stack, and return resolution.
   - `FunctionCallLifecycleVisualizer.tsx`: Parameter binding and frame allocation.
   - `LoopExecutionFlowVisualizer.tsx`: Iteration cycles, counter state, and termination conditions.
   - `StringSlicingVisualizer.tsx`: String index bounds, step slicing, and negative indices.
   - `VariableReferenceMemoryVisualizer.tsx`: Stack pointer arrows to heap allocated objects and garbage collection.

2. **Pack B — Object-Oriented & Runtime Mechanics (5 components):**
   - `ExceptionFlowVisualizer.tsx`: Try/catch/finally call stack unwinding.
   - `HashMapBucketsVisualizer.tsx`: Hash codes, modulo bucketing, and collision linked lists.
   - `JVMMemoryVisualizer.tsx`: JVM Eden, Survivor, Tenured, and Metaspace memory pools.
   - `OOPObjectsVisualizer.tsx`: Class blueprints, instance heap allocation, and method dispatch.
   - `ThreadTimelineVisualizer.tsx`: Concurrency, mutex locks, and thread context switches.

3. **Pack C — Web & Systems Architecture (14 components):**
   - `CICDPipelineVisualizer.tsx`: Build, test, and container deployment stages.
   - `CSSBoxModelVisualizer.tsx`: Content, padding, border, and margin dimensional inspection.
   - `DatabaseBTreeVisualizer.tsx`: B-Tree index node splitting, balance, and search paths.
   - `DockerContainerEngineVisualizer.tsx`: Host kernel, cgroups, namespaces, and image layers.
   - `DOMTreeVisualizer.tsx`: Hierarchical DOM nodes, parent/child relationships, and mutation.
   - `EventLoopVisualizer.tsx`: Call stack, Web APIs, task queue, and microtask queue.
   - `FlexboxGridLayoutVisualizer.tsx`: Flex container axes, justification, and alignment.
   - `HTTPRequestResponseVisualizer.tsx`: Headers, payload, status codes, and TLS handshake.
   - `JWTAuthFlowVisualizer.tsx`: Header, payload, cryptographic signature verification flow.
   - `LayeredArchitectureVisualizer.tsx`: Presentation, application, domain, and persistence layers.
   - `LexicalScopeClosureVisualizer.tsx`: Scope chaining and enclosed variable retention.
   - `MiddlewarePipelineVisualizer.tsx`: Onion-style request/response middleware filters.
   - `ReactFiberTreeVisualizer.tsx`: Work-in-progress tree, reconciler, and commit phases.
   - `SQLJoinsVisualizer.tsx`: Venn diagrams and row-level Cartesian product matching for INNER/LEFT/RIGHT/FULL joins.

4. **Pack D — Data Analytics & Databases (4 components):**
   - `ExcelGridVisualizer.tsx`: Spreadsheet cell grid, formula dependency chains, and calculations.
   - `SQLStepperVisualizer.tsx`: SQL query execution phases (FROM, WHERE, GROUP BY, HAVING, SELECT, ORDER BY).
   - `StatisticalDistributionsVisualizer.tsx`: Normal, binomial, and skewed distribution histograms with mean/std controls.
   - `TableOperationsVisualizer.tsx`: Data filtering, column transformations, and groupby aggregations.

5. **Pack E — Multi-Domain Enterprise & ML (8 components):**
   - `ConceptArchitectureDiagramVisualizer.tsx`: Generic multi-tier architecture block diagrams.
   - `DataPipelineOrchestratorVisualizer.tsx`: DAG task dependencies, backfills, and retry handling.
   - `DesignSystemTokensVisualizer.tsx`: Color palettes, typography scales, and token inheritance.
   - `EnterpriseIntegrationVisualizer.tsx`: Message queues, ESBs, and pub/sub event routers.
   - `ModelEvaluationVisualizer.tsx`: Confusion matrix, ROC curve, precision/recall trade-offs.
   - `NeuralNetworkVisualizer.tsx`: Layered neurons, forward propagation weights, and activations.
   - `StreamProcessingVisualizer.tsx`: Sliding window event streaming and watermarks.
   - `WireframeUserFlowVisualizer.tsx`: UI screen transitions and user journey wireframes.

---

### 6.2 Technical Reality: 3D Claims vs Actual Rendering Implementation

> [!NOTE]
> **Investigation into '3D' Rendering Claims:**
> - In `frontend/src/components/curriculum/visualizers/VisualizerHost.tsx`, the UI displays a badge: **'Interactive 3D / Runtime Simulation'**.
> - In `registry.tsx`, multiple visualizers are categorized with `kind: '3d'`.
> - **Actual Technical Implementation:** Detailed disk inspection of all 39 TSX files confirmed that **there is ZERO Three.js, WebGL, or Canvas 3D rendering in the repository**.
> - All visualizers are built using standard **React state, Tailwind CSS, SVG vectors, and CSS 2.5D perspective transforms** (e.g. `CSSBoxModelVisualizer` uses `-rotate-6 rotate-x-12 skew-y-3`).
> - While these 2D and 2.5D interactive steppers are educationally effective and lightweight, marketing them as 'True 3D' is technically inaccurate.

### 6.3 Missing Visualizer Component
- **FDE Day 11 Requirement:** `HMACSignatureVerificationVisualizer` (for webhook security and API signature hashing) **does not exist in the repository**. It must be authored during Phase 2.

### 6.4 Registry & Database Wiring Discrepancy
- Although 39 visualizers exist on disk and in `registry.tsx`, the majority of concept blocks in `opportunity.db` default to generic visual blocks or lack parameterized bindings to the daily code examples.
- In Phase 2, each of the 70 daily modules must be dynamically mapped to its domain-relevant visualizer with day-specific step captions and parameters.

---
## 7. Student Journey & Delivery Verification

An end-to-end audit of the student learning workflow was conducted across all system layers:

```mermaid
flowchart LR
    A[Student Login] --> B[Domain Selection]
    B --> C[Curriculum Day Runner]
    C --> D[Concept Reader & Pedagogy]
    D --> E[Interactive Visualizer Host]
    E --> F[Daily Practical Task / Drill]
    F --> G[Quick Check MCQs]
    G --> H[Daily Reflection & Progress Save]
```

### 7.1 Stage-by-Stage Verification Findings

1. **Registration & Domain Selection:**
   - User registration (`POST /auth/register`) and profile enrollment work as intended.
   - **Blocker:** If a student selects 'Forward Deployed Engineer', their profile is saved, but subsequent navigation immediately breaks because the curriculum API rejects the domain.

2. **Curriculum Day Runner (`/curriculum/day/[weekNum]/[dayNum]`):**
   - The day runner frontend successfully calls `curriculumApi.getDay(weekNumber, dayNumber)`.
   - Renders day header, preparation checklist, concept cards, and daily drill.

3. **Concept Reader Modal (`ConceptReader.tsx`):**
   - Features multi-tab learning: Short Lesson, Theory Deep Dive, Visual Model, Working Code Example, and Adaptive Pedagogy Tiers (`beginner`, `intermediate`, `advanced`, `master`).
   - Concept completion works via `POST /curriculum/concepts/{concept_id}/complete`.

4. **Visualizer Host (`VisualizerHost.tsx`):**
   - Renders registered visualizers with playback controls (Play/Pause, Step Forward/Back, Scrubber Slider, Speed Multiplier, Reduced Motion toggle, Fullscreen, and Accessible Transcript).
   - Gracefully renders a clean fallback card if a visualizer ID is unrecognized.

5. **Practice Drills & Sandboxed Code Execution (`TaskCard.tsx`):**
   - Supports progressive hint unlocking (Levels 1, 2, 3) via `POST /curriculum/tasks/{task_id}/hints/{hint_level}`.
   - Student code execution connects to `POST /curriculum/tasks/{task_id}/run`.
   - **Blocker 1 (Java Docker Dependency):** Java tasks fail with `environment_unavailable` if Docker is not running.
   - **Blocker 2 (Java & FDE Solution Leak):** Starter code in `day_tasks` is pre-populated with the exact reference solution.

6. **Quick Check MCQs & Server-side Grading:**
   - Answers are submitted to `POST /curriculum/quick-checks/{question_id}/answer`.
   - The server validates the answer against `correct_option_index` and returns the explanation.
   - **Blocker:** In 4 of 5 domains, selecting Option A always returns `is_correct: true`.

7. **Daily Wrap-up Reflection & Progress Save:**
   - Students submit `what_learned` and `what_confused` via `POST /curriculum/days/{day_id}/reflection`.
   - Successfully updates `student_day_progress` to `completed` and unlocks the subsequent day.

---
## 8. Technical Discrepancies

During codebase and database schema cross-examination, several architectural discrepancies were identified:

1. **Relational Structure: `quick_check_questions` Linked to `concept_id`, Not `day_id`:**
   - In the database schema, `quick_check_questions` has foreign key `concept_id (VARCHAR)`, not `day_id`.
   - In `curriculum_days`, there is a legacy JSON column `recap_questions`, which contains 29 questions for Python, 14 for Full Stack, and 0 for Java/DA/FDE.
   - The API service joins through `concepts` to collect quick checks for the day. Days where concepts have fewer quick checks result in low MCQ counts.

2. **Hardcoded Authoring Gate in API Service:**
   - In `backend/app/services/profile_service.py`:
     ```python
     def is_domain_in_authoring(domain_name: str | None) -> bool:
         if not domain_name: return False
         normalized = domain_name.strip().lower()
         return "forward deployed" in normalized or "fde" in normalized
     ```
   - In `backend/app/api/curriculum.py` (lines 97 & 130), this triggers an explicit HTTP 400 error. FDE cannot be tested by any student until this gate is lifted in Phase 2.

3. **Language Normalization & Host Subprocess Gate:**
   - `backend/app/services/code_runner_service.py` requires `ALLOW_UNSAFE_HOST_EXECUTION=True` in environment configuration when running outside Docker.
   - For student pilot deployments without Docker, this setting must be explicitly configured, or Python and JavaScript sandboxes will fail.

---
## 9. Missing and Incorrect Content Inventory

### 9.1 Missing Educational Content Across Domains
- **Python Developer:**
  - Missing: Dictionaries (`dict`), Sets (`set`), Tuples (`tuple`), List/Dict Comprehensions.
  - Missing: Exception Handling (`try`, `except`, `finally`, custom exceptions).
  - Missing: Object-Oriented Programming (Classes, `__init__`, inheritance, encapsulation).
  - Missing: File Handling (`open`, `read`, `write`, context managers).
  - Missing: HTTP API consumption (`requests`/`httpx`) and Unit Testing basics (`pytest`).
  - Rebalancing required: 72.4% Option A bias across existing 246 MCQs.

- **Java Developer:**
  - Missing: Classes, Objects, Constructors, Instance variables vs Local variables.
  - Missing: Encapsulation, Getters/Setters, Access modifiers (`public`, `private`, `protected`).
  - Missing: Inheritance (`extends`), Method Overriding, Polymorphism.
  - Missing: Interfaces (`implements`) and Abstract Classes.
  - Missing: Java Collections Framework (`ArrayList`, `HashMap`, `HashSet`).
  - Missing: Exception Handling (`try`, `catch`, `finally`, checked vs unchecked exceptions).
  - Missing: Distinct task starter code (currently identical to solution).
  - Missing: 108 MCQs (only 42 exist; target is 150); 100% Option A bias must be eliminated.

- **Full Stack Web Developer:**
  - Missing: JavaScript Fundamentals (Variables, Data Types, Conditionals, Loops, Functions).
  - Missing: DOM Manipulation (`querySelector`, element creation, attribute/class modification).
  - Missing: Event Handling (`addEventListener`, click/input/submit events).
  - Missing: Asynchronous JavaScript (`async`/`await`, Promises, `fetch()` API).
  - Missing: Backend API interaction and JSON data rendering.
  - Missing: 46 MCQs (only 104 exist; target is 150); 100% Option A bias must be eliminated.

- **Data Analyst:**
  - Missing: Relational Database Fundamentals & SQL (`SELECT`, `WHERE`, `ORDER BY`, `GROUP BY`, `HAVING`).
  - Missing: SQL Joins (`INNER`, `LEFT`, `RIGHT`) and Aggregations (`COUNT`, `SUM`, `AVG`).
  - Missing: Python for Data Analysis (NumPy arrays, Pandas DataFrames).
  - Missing: Data Cleaning, Filtering, Missing Value Handling, and Groupby operations in Pandas.
  - Missing: Exploratory Data Analysis (EDA) and Summary Statistics.
  - Missing: 46 MCQs (only 104 exist; target is 150); 100% Option A bias must be eliminated.

- **Forward Deployed Engineer:**
  - Missing: Entire authentic 14-day syllabus (all 14 days currently consist of duplicated placeholder text).
  - Missing: Enterprise Problem Discovery & Scoping.
  - Missing: Python Automation, Data Pipelines & ETL Scripting.
  - Missing: REST API Integration, Authentication & Webhook Ingestion.
  - Missing: System Reliability, Error Recovery, Retries, and Incident Diagnostics.
  - Missing: Visualizer component `HMACSignatureVerificationVisualizer`.
  - Missing: 108 MCQs (only 42 synthetic stubs exist; target is 150); 100% Option A bias must be eliminated.

---
## 10. Prioritized Remediation Plan for Phase 2

Remediation must proceed in five strictly sequenced, dependency-ordered workstreams:

```mermaid
flowchart TD
    P1[Phase 2A: Curriculum Restructuring & Authoring] --> P2[Phase 2B: Task Repair & Starter Code Differentiation]
    P2 --> P3[Phase 2C: 750 MCQ Authoring & Balanced Distribution]
    P3 --> P4[Phase 2D: Visualizer Authoring & Dynamic DB Wiring]
    P4 --> P5[Phase 2E: Runtime Unblocking & Sandbox Fallback Hardening]
```

### Workstream 2A: Core Curriculum Restructuring & Authoring
1. **Author Forward Deployed Engineer (FDE) Track from Scratch (Days 1–14):** Build a complete 14-day curriculum covering enterprise integration, Python ETL, API clients, authentication, and deployment automation.
2. **Restructure Java Developer (Days 8–14):** Replace repetitive procedural loop/array days with OOP (Classes, Inheritance, Polymorphism, Interfaces), Collections (`ArrayList`, `HashMap`), and Exception Handling.
3. **Restructure Full Stack Web Developer (Days 8–14):** Replace advanced CSS repetition with JavaScript Fundamentals, DOM Manipulation, Event Listeners, and Asynchronous Fetch API integration.
4. **Restructure Data Analyst (Days 1–14):** Condense theoretical lifecycle into Days 1–2; introduce Spreadsheet Drills on Days 3–5; introduce Foundational SQL on Days 6–10; introduce Python & Pandas Data Analysis on Days 11–14.
5. **Expand Python Developer (Days 8–14):** Incorporate Collections (`dict`, `set`, comprehensions), File I/O, OOP basics, and Exception Handling.

### Workstream 2B: Practical Task Differentiation
1. Differentiate starter code from reference solutions across all 70 daily tasks in `day_tasks`.
2. Ensure every task has clear automated verification criteria, expected outputs, and progressive hints (Levels 1, 2, 3).

### Workstream 2C: 750-Question MCQ Assessment Engine
1. Author 600 new quick check questions to cover deficits in Java, Full Stack, Data Analyst, and FDE, and align with new syllabus topics.
2. Re-balance options across all 750 questions, ensuring an even distribution of correct options (approximately 25% for A, B, C, and D).
3. Write comprehensive explanations for every question explaining both why the correct answer is right and why each distractor is incorrect.

### Workstream 2D: Visualizer Authoring & Dynamic DB Wiring
1. Author the missing `HMACSignatureVerificationVisualizer.tsx` in `packE` and register it in `registry.tsx`.
2. Update all concept blocks in the database to bind directly to specific visualizer components with tailored step captions and parameters.

### Workstream 2E: Runtime Unblocking & Sandbox Hardening
1. Remove the authoring gate in `backend/app/services/profile_service.py` and `backend/app/api/curriculum.py` to activate FDE.
2. Ensure sandbox execution gracefully supports campus environments without Docker by configuring secure host subprocess execution with environment scrubbing.

---
## 11. Exact Acceptance Criteria for Phase 2 Implementation

Phase 2 will be deemed successful and complete ONLY when every item on the following checklist is verified:

- [ ] **Criterion 1 (Domain Parity):** Exactly 5 domains are active and fully accessible via the API without any HTTP 400 authoring blocks.
- [ ] **Criterion 2 (70-Day Syllabus Complete):** Exactly 70 daily modules exist (14 per domain) with genuine educational depth, accurate mental models, and zero duplicated placeholder titles.
- [ ] **Criterion 3 (Essential Skill Coverage):**
  - Python covers procedural syntax, collections, comprehensions, file I/O, OOP, and exceptions.
  - Java covers syntax, OOP (classes, inheritance, polymorphism, interfaces), collections, and exceptions.
  - Full Stack covers HTML, CSS, JavaScript, DOM manipulation, events, and fetch API.
  - Data Analyst covers spreadsheets, SQL queries/joins, and Python/Pandas.
  - FDE covers discovery, Python ETL, API integrations, webhooks, and debugging.
- [ ] **Criterion 4 (750 Verified MCQs):** Exactly 150 MCQs per domain (10/day for standard days, 15/day for milestone Days 7 & 14). Total = 750 MCQs.
- [ ] **Criterion 5 (Balanced Option Distribution):** No single option index (0, 1, 2, 3) exceeds 35% of the questions in any domain. Option A bias is eliminated.
- [ ] **Criterion 6 (Explanatory Depth):** 100% of the 750 MCQs possess non-trivial, educationally sound explanations.
- [ ] **Criterion 7 (70 Differentiated Tasks):** Every day has a practical task where `starter_code != reference_solution`, with 3 progressive hints and runnable verification criteria.
- [ ] **Criterion 8 (Visualizer Parity):** `HMACSignatureVerificationVisualizer` is created and all 70 days have dynamically wired visualizer blocks in their concepts.
- [ ] **Criterion 9 (Sandbox Execution):** Python, Java, SQL, and JavaScript tasks execute reliably without requiring Docker on development/campus test environments.
- [ ] **Criterion 10 (Automated Test Pass):** 100% of backend tests (`pytest backend/tests`) and frontend linting/typechecks pass cleanly.

---
## 12. Overall Controlled College Pilot Readiness Verdict

> [!IMPORTANT]
> **FORMAL AUDIT CONCLUSION: PHASE 1 COMPLETED — DO NOT LAUNCH PILOT YET**  
> OpportunityAI has demonstrated outstanding architectural bones: an intuitive day runner UI, rich interactive 2D/2.5D visualizers, multi-tier adaptive pedagogy, and a robust hint/sandbox backend service.  
> However, **the educational curriculum and assessment engine inside the database are critically compromised** by the 100% Option A bias, severe topic omissions in Java/Full Stack/Data Analyst, MCQ volume deficits, and unauthored FDE placeholder strings.  
> **Recommendation:** Maintain the deployment hold. Execute **Phase 2 (Implementation & Remediation)** in accordance with the prioritized workstreams outlined above. Upon completion and verification against the 10 acceptance criteria, OpportunityAI will deliver a transformative, world-class 14-day learning experience for college students.
