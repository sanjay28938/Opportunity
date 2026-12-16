# R8 Duplicate Concepts and Editorial Holds Review

**Date:** 2026-12-13  
**Scope:** Read-only investigation in `D:\Opportunity` (Main app) only. Live DB `D:\Opportunity\backend\opportunity.db` was opened with SQLite URI `mode=ro`. `D:\Opportunity-Pilot` and all services were not touched.

> **No changes were made.** No database rows were published, archived, deleted, renamed, merged, renumbered or otherwise modified. No code was modified. The only file written by this review is this report: `D:\Opportunity\docs\R8_DUPLICATE_AND_EDITORIAL_REVIEW.md`. Every repair described in §8 is a proposal requiring separate explicit approval.

## Executive summary

| # | Item | Count | Classification |
|---|---|---:|---|
| 1a | Domain 2 published `w*` vs `d2_w*` pairs, weeks 3-26 | 504 pairs / 1008 concepts | **Genuine duplicate** |
| 1b | Domain 2 published `py_w1*` set, week 1 days 1-3 | 7 concepts | **Legitimate distinct** (not duplicates of each other/day mates; see compatibility note §1.3) |
| 2a | Roadmap title repetitions, all domains | 182/domain; runs of 4-5 | **Legitimate repeat** (by design) |
| 2b | Day-7 weekly-review title reuse, Domains 3-4; short-title revisits, Domain 3 | D3: 3 titles x18, 3 titles x3, 3 titles x2, 1 title x3; D4: 3 titles x23 | **Legitimate repeat** (same title, distinct week-specific content) |
| 3 | Domain 2 legacy drafts `py_w3*`/`py_w4*` | 24 drafts | **Legacy + compatibility** |
| 4 | `d3_w3d1_c1` (sole `reviewed` concept) | 1 | **Editorial hold** (+ compatibility edge into published mates) |
| 5 | Archived concepts | 257 | **Legacy** - confirm stay archived |
| 6 | Published `(day_id, order_index)` collisions | 504 groups / 1008 concepts, Domain 2 only | Consequence of 1a - **genuine duplicate** |

Headline facts:

- Domain 2 weeks 3-26 carry **both** copies of every core concept: `w{week}d{day}_c{n}` and `d2_w{week}d{day}_c{n}` on the same `day_id` at the same `order_index`, with **byte-identical `content_blocks` in 504/504 pairs**, identical titles, and identical quick-check sets (2 per copy, full question/options/answer/explanation identical in 504/504 pairs).
- All 504 published ordering collisions in the entire DB are exactly these pairs. No other domain has a published `(day_id, order_index)` collision.
- The 24 Domain 2 drafts are not harmless shelved content: 24 published concepts use them as prerequisites and 14 week-3/4 tasks (21 references) require them, while their topics do not match their day titles. Publishing them as-is would collide at 24/24 slots.
- The sole `reviewed` concept `d3_w3d1_c1` is **not** a duplicate: it is the order-1 concept of its day, its published mates `c2`-`c4` depend on it in a chain, and it is structurally short (4 blocks vs 6 for mates).

## 0. Snapshot and method

Concept status totals in the live DB at review time (8482 concepts): published 8200, archived 257, draft 24, reviewed 1. By domain: D1 Java 728 published / 27 archived; D2 Python 1232 published / 100 archived / 24 draft; D3 Full Stack 840 published / 40 archived / 1 reviewed; D4 Data Analyst 850 / 48; D5 Forward Deployed 728 / 42; D6 Backend, D7 Data Scientist, D8 AI/ML, D9 Data Engineer, D10 UI/UX 728 published each, no archived/draft/reviewed; D11 AI Engineer 182 published (roadmap only).

Method: concepts joined `curriculum_days -> curriculum_weeks -> domains`; `content_blocks` compared as stored JSON text and parsed for block types/lengths; token-Jaccard similarity computed on parsed block text for day-mate comparisons; prerequisites parsed from JSON; quick checks counted from `quick_check_questions.concept_id`; task references counted from `day_tasks.requires_concepts` JSON; ordering collisions grouped by published `(day_id, order_index)`. Title duplication grouped by exact `title` per domain (a case/whitespace-normalised re-check found 0 additional groups). `shared_from_concept_id` is NULL for every concept in the DB (0 rows), so no duplicate below is a `shared_from` share.

## 1. Domain 2 duplicate published concepts

### 1.1 `w*` vs `d2_w*` - 504 genuine-duplicate pairs (weeks 3-26)

Domain 2 has 546 `bare_w`/`d2_w*` ID pairs in total (`d2_` + bare ID): weeks 1-2 (42 pairs) are **both archived**, weeks 3-26 (24 weeks x 21 = **504 pairs**) are **both published**. The weeks 1-2 handling (archive both copies, publish a single replacement set) is the precedent the weeks 3-26 set does not follow.

For every one of the 504 published pairs, verified directly row-to-row:

- **Same slot:** same `day_id`, same `order_index` (1, 2 or 3), same week/day - 504/504.
- **Same title:** identical `title` - 504/504.
- **Identical content:** `content_blocks` JSON text byte-identical - 504/504. Lengths 7746-9135 chars (mean 8382.9, median 8364), equal within each pair. Block profile for all 1008 concepts: 6 blocks `[theory_deep_dive, points, takeaway, example, visual, program]` (the only other profile in Domain 2 weeks 3-26 published rows is the 168 roadmap concepts).
- **All other fields identical** except `id`, `prerequisites` and timestamps (`created_at`/`updated_at` differ in 504/504): `estimated_minutes`, `difficulty`, `tier`, `is_core`, `version`, `visual_needed`, `visual_waived`, `reviewer_note` (NULL both), `shared_from_concept_id` (NULL both) all match in 504/504 pairs.
- **Quick checks:** exactly 2 per copy (504/504 pairs); the ordered (question, options, correct_option_index, explanation) tuples are fully identical in 504/504 pairs.
- **Tasks:** asymmetric. Bare `w*` copies in weeks 5-26 each have exactly 1 `day_tasks.requires_concepts` reference (462 concepts / 462 references, e.g. `task_w5d1` requires `w5d1_c1..c3`); bare copies in weeks 3-4 have 0 (their day tasks reference the §3 drafts instead); `d2_w*` copies have **0 task references in 504/504 pairs**.
- **Prerequisites - one interwoven chain:** not two parallel chains, but a single chain alternating copies. Weeks 5-26 pattern per day: `d2_..._c1 <- (prev day bare c3)` then `bare_c1 <- d2_c1`, `d2_c2 <- bare_c1`, `bare_c2 <- d2_c2`, `d2_c3 <- bare_c2`, `bare_c3 <- d2_c3`. Counts: every `d2_w*` copy has exactly 1 inbound prerequisite edge (504/504, all from a bare concept); 503/504 bare copies have exactly 1 inbound (all from the next `d2_w*` copy), the exception being the terminal `w26d7_c3` (0 inbound; its own prerequisite is its twin `d2_w26d7_c3`). Bare prerequisites: 480 point at their own `d2_` twin, 24 point at a §3 draft (weeks 3-4 `c1`/`c2` slots and week-3/4 day-7 `c1`). `d2_` prerequisites: 504 point at a bare concept - the first, `d2_w3d1_c1`, points at **archived** `w2d7_c3`, the remaining 503 at the preceding bare slot.

Example (Domain 2, week 3 day 1, `day_id` 15) - the two published copies plus the draft interleaved in the chain:

```
d2_w3d1_c1 (published, oi1, prereq [w2d7_c3 archived])
  -> py_w3d1_class_blueprint (DRAFT, oi1, prereq [d2_w3d1_c1])   <- see section 3
  -> w3d1_c1 (published, oi1, prereq [py_w3d1_class_blueprint])
  -> d2_w3d1_c2 (published, oi2, prereq [w3d1_c1])
  -> py_w3d1_instance_vs_class_attr (DRAFT, oi2, prereq [d2_w3d1_c2])
  -> w3d1_c2 (published, oi2, prereq [py_w3d1_instance_vs_class_attr])
  -> d2_w3d1_c3 (published, oi3, prereq [w3d1_c2])
  -> w3d1_c3 (published, oi3, prereq [d2_w3d1_c3])
```

**Classification 1a: genuine duplicate (504 pairs).** Students served published Domain 2 weeks 3-26 see each concept twice per slot. No content, QC, metadata or task advantage distinguishes the copies except: bare copies carry all weeks 5-26 task references, and the prerequisite chain alternates between copies, so either copy can only be retired together with a prerequisite rewrite (§8, R8-A).

Exact ID pattern (full enumerated list in Appendix A): for every week `W` in 3..26, day `D` in 1..7, slot `N` in 1..3: `w{W}d{D}_c{N}` and `d2_w{W}d{D}_c{N}`, e.g. `w3d1_c1`/`d2_w3d1_c1` ... `w26d7_c3`/`d2_w26d7_c3`.

### 1.2 Context: Domain 2 weeks 1-2 published set

Weeks 1-2 are **not** duplicated in published form: each day has 3 published concepts at orders 1-3 plus 1 roadmap concept at order 100+day-1 (4 published/day, 28/week). Week 1: `py_w1*` (7, §1.3) + `py_v2_w1*` (14); week 2: `py_v2_w2*` (21). The bare/`d2_` week 1-2 sets (42 pairs) and 16 legacy `py_w*` concepts are archived (§5).

### 1.3 `py_w1*` published set - 7 concepts, legitimate distinct

| ID | Title | Week/Day/OI | content_blocks len | Blocks | Prerequisites | QC | Task refs |
|---|---|---|---:|---|---|---:|---:|
| `py_w1d1_setup_runtime` | Python Runtime, Scripts, and Print Output | w1d1 oi1 | 1649 | 6 | - | 3 | 1 |
| `py_w1d1_variables_memory` | Variables, Dynamic Typing, and Object References | w1d1 oi2 | 1596 | 6 | py_w1d1_setup_runtime | 3 | 2 |
| `py_w1d1_input_type_casting` | User Input Ingestion and Explicit Type Conversion | w1d1 oi3 | 1442 | 6 | py_w1d1_variables_memory | 3 | 1 |
| `py_w1d2_arithmetic_precedence` | Arithmetic Operators, Floor Division, Modulo, and Precedence | w1d2 oi1 | 1474 | 6 | py_w1d1_input_type_casting | 3 | 1 |
| `py_w1d2_string_slicing` | String Indexing, Slicing, and Formatting with F-Strings | w1d2 oi2 | 1649 | 6 | py_w1d2_arithmetic_precedence | 3 | 2 |
| `py_w1d3_conditionals_flow` | If-Elif-Else Decision Trees and Truthy/Falsy Evaluation | w1d3 oi1 | 1502 | 6 | py_v2_w1d2_while_loops | 3 | 1 |
| `py_w1d3_functions_def` | Function Definitions, Return Semantics & Call Stacks | w1d3 oi2 | 1626 | 6 | py_w1d3_conditionals_flow | 0 | 1 |

Evidence they are **not** duplicates: distinct titles/topics occupying unique orders 1-3 on week-1 days 1-3 (day 1: all three py_w1; day 2: py_w1 at oi1-2 + `py_v2_w1d2_while_loops` at oi3; day 3: py_w1 at oi1-2 + `py_v2_w1d3_scope_params` at oi3). Their archived bare/`d2_` counterparts for the same slots are archived, not published. No two have identical content; maximum token-Jaccard against any same-day mate (published or archived) is 0.233 (`py_w1d3_functions_def` vs `py_v2_w1d3_scope_params`, related but distinct scope/parameter topics; all other maxima <= 0.216). Format matches the published `py_v2` set exactly: 6 blocks `[theory_deep_dive, points, example, common_mistakes, key_terms, summary]`, lengths 1442-1649 chars (mean 1562.6) vs `py_v2` 1690-2459 (mean 1967.2). Prerequisites form a clean published chain, with the single cross-family link worth noting: `py_w1d3_conditionals_flow` requires `py_v2_w1d2_while_loops` (the immediate published predecessor, w1d2 oi3) - order-consistent, not a defect.

Two compatibility/editorial notes attached to this set (not duplication): (a) `py_w1d3_functions_def` has **0 quick checks** (the other six have 3; all 35 `py_v2` concepts also have 0); (b) the next published concept in sequence, `py_v2_w1d4_lists`, requires `py_w1d3_default_keyword_args` - an ID that **does not exist anywhere in the DB** (the only missing prerequisite target among all published concepts globally; proposed fix in §8, R8-C). Inbound edges into the py_w1 seven also come from the archived week-1 bare chain (e.g. archived `w1d1_c1` requires `py_w1d1_setup_runtime`).

The 4 archived `py_w1d4-d7` concepts (`py_w1d4_loops_iteration`, `py_w1d5_functions_scope`, `py_w1d6_cli_architecture`, `py_w1d7_weekly_recap`; 7/7/5/2 blocks, lengths 3280/3489/2039/522, prerequisites pointing at archived `d2_w1d{4..7}_c1`, 0 task refs) are the legacy predecessors replaced on days 4-7 by `py_v2_w1d4-d7`. Classification: **legacy** (see §5), not part of the published duplicate problem.

**Classification 1b: legitimate distinct.** No repair proposed for these 7 except the single missing-edge fix R8-C and, separately, any editorial QC completion (out of R8 scope).

## 2. Duplicate titles among published concepts, per domain

Exact-title groups with count > 1 among **published** concepts only (8200 concepts). Summary per domain:

| Domain | Published | Duplicate-title groups | Concepts in groups | Roadmap-only groups | Non-roadmap groups | Max count |
|---|---:|---:|---:|---:|---:|---:|
| 1 - Java Developer | 728 | 40 | 182 | 40 | 0 | 5 |
| 2 - Python Developer | 1232 | 544 | 1190 | 40 | 504 | 5 |
| 3 - Full Stack Web Developer | 840 | 50 | 254 | 40 | 10 | 18 |
| 4 - Data Analyst | 850 | 43 | 251 | 40 | 3 | 23 |
| 5 - Forward Deployed Engineer | 728 | 38 | 182 | 38 | 0 | 5 |
| 6 - Backend Developer | 728 | 40 | 182 | 40 | 0 | 5 |
| 7 - Data Scientist | 728 | 40 | 182 | 40 | 0 | 5 |
| 8 - AI / Machine Learning Engineer | 728 | 39 | 182 | 39 | 0 | 5 |
| 9 - Data Engineer | 728 | 40 | 182 | 40 | 0 | 5 |
| 10 - UI/UX Designer | 728 | 40 | 182 | 40 | 0 | 5 |
| 11 - AI Engineer | 182 | 40 | 182 | 40 | 0 | 5 |

Totals: 954 duplicate-title groups (437 roadmap-only, 517 non-roadmap). Non-roadmap groups exist in only three domains: Domain 2 (504 groups, count 2 = §1.1 genuine duplicates), Domain 3 (10 groups), Domain 4 (3 groups). All other domains: every repeated published title is roadmap.

### 2.1 Roadmap repetitions - legitimate repeat (by design)

Every domain has exactly 182 published `roadmap_*` concepts (26 weeks x 7 days, `order_index` 100-106, one per day). Titles repeat in consecutive-day runs that cross week boundaries: per domain 38-40 distinct roadmap titles, made up of runs of length 5 (254 groups across all domains) and 4 (183 groups) - e.g. Domain 2 `roadmap_python_developer_w1d1..w1d5` all titled "How programs run; source code, runtime and operating system basics", then `w1d6..w2d3` "Variables, types, input/output, operators and expressions". Content is **not** copied: within every roadmap title group, all members have distinct `content_blocks` (254 groups of 5/5 distinct, 183 groups of 4/4 distinct; Domain 2 lengths 1154-1363 chars, varying by day). This is the intended multi-day topic-block pattern (a ~5-day topic with day-specific bodies), not duplication. Minor naming note only: the run length is 4 for 18 of 40 topics in most domains (22x5 + 18x4 = 182), so "5-day topic" is approximate.

**Classification 2a: legitimate repeat. No repair.**

### 2.2 Non-roadmap repetitions outside Domain 2 - legitimate repeat

| Domain | Title (exact, as stored) | Count | IDs (pattern) | Content check |
|---|---|---:|---|---|
| 3 | Forward Look & Upcoming Stack Preparation — Weekly Review | 18 | `d3_w3d7_c3 ... d3_w22d7_c3` | distinct content per concept |
| 3 | Recap & Concept Consolidation — Weekly Review | 18 | `d3_w3d7_c1 ... d3_w22d7_c1` | distinct content per concept |
| 3 | Targeted Code Review & Refactoring — Weekly Review | 18 | `d3_w3d7_c2 ... d3_w22d7_c2` | distinct content per concept |
| 3 | Environment variables | 3 | `d3_w14d5_c3, d3_w19d4_c4, d3_w20d2_c4` | distinct content per concept |
| 3 | Forward Look & Upcoming Stack Preparation — Revision and review | 3 | `d3_w15d7_c3, d3_w16d7_c3, d3_w25d7_c3` | distinct content per concept |
| 3 | Recap & Concept Consolidation — Revision and review | 3 | `d3_w15d7_c1, d3_w16d7_c1, d3_w25d7_c1` | distinct content per concept |
| 3 | Targeted Code Review & Refactoring — Revision and review | 3 | `d3_w15d7_c2, d3_w16d7_c2, d3_w25d7_c2` | distinct content per concept |
| 3 | State | 2 | `d3_w14d4_c2, d3_w24d5_c2` | distinct content per concept |
| 3 | User stories | 2 | `d3_w15d1_c1, d3_w23d4_c3` | distinct content per concept |
| 3 | Wireframes | 2 | `d3_w15d1_c3, d3_w23d5_c4` | distinct content per concept |
| 4 | Forward Look & Upcoming Stack Preparation | 23 | `d4_w3d7_c3 ... d4_w25d7_c3` | distinct content per concept |
| 4 | Recap & Concept Consolidation | 23 | `d4_w3d7_c1 ... d4_w25d7_c1` | distinct content per concept |
| 4 | Targeted Code Review & Case Walkthrough | 23 | `d4_w3d7_c2 ... d4_w25d7_c2` | distinct content per concept |

Checks behind the classification:

- **Domain 4 (3 titles x 23):** `Recap & Concept Consolidation`, `Targeted Code Review & Case Walkthrough`, `Forward Look & Upcoming Stack Preparation` - the `c1`/`c2`/`c3` slots of day 7 in every week 3-25 (`d4_w{W}d7_c{1..3}`). All 23 bodies per title are distinct (23/23 distinct `content_blocks` hashes per title, lengths ~8682-9679). Weekly day-7 consolidation slots with a fixed generic title and week-specific body.
- **Domain 3 (3 titles x 18 + 3 titles x 3):** the same day-7 slot pattern with the `... Weekly Review` suffix in weeks 3-14 and 17-22 (18 each, all bodies distinct), and a `... Revision and review` suffix variant for weeks 15, 16, 25 (3 each, distinct).
- **Domain 3 short-title revisits:** `Environment variables` x3 (`d3_w14d5_c3` TypeScript/Node day, `d3_w19d4_c4` Docker Compose day, `d3_w20d2_c4` deploy day - lengths 7696/7678/7795, distinct); `State` x2 (`d3_w14d4_c2` TypeScript-with-React day vs `d3_w24d5_c2` frontend-scaffolding day); `User stories` x2 (w15 planning vs w23 capstone requirements); `Wireframes` x2 (w15 planning vs w23 capstone architecture). Same short topic label revisited in a later, different context; bodies distinct.

**Classification 2b: legitimate repeat.** The only genuine-duplicate titles in the DB are the 504 Domain 2 count-2 groups of §1.1. Generic/reused titles (notably day-7 consolidation titles and one-word Domain 3 titles) may be worth an editorial naming pass someday, but that is not duplication and no R8 repair is proposed for them.

## 3. The 24 Domain 2 legacy drafts (`py_w3*`/`py_w4*`)

All 24 drafts in the DB are Domain 2, weeks 3-4, `day_id` 15-28, status `draft`, `reviewer_note` = `NEEDS HUMAN REVIEW`, each with exactly 3 quick checks. Pattern per week: days 1-5 have 2 drafts (oi1, oi2), day 6 has 1 draft (oi1), day 7 has 1 recap draft (oi1) - 12 per week. Exact list:

| ID | Wk/Day (day_id) OI | Title | content len / blocks | Day title (published curriculum) | Prerequisites | QC | Task refs | Inbound (published dependent) |
|---|---|---|---:|---|---|---:|---:|---|
| `py_w3d1_class_blueprint` | w3d1 (15) oi1 | Class Definitions, __init__ Constructor, and the self Pointer | 3866 / 7 | Python Lists & Dynamic Array Over-Allocation | d2_w3d1_c1 | 3 | 1 | w3d1_c1 |
| `py_w3d1_instance_vs_class_attr` | w3d1 (15) oi2 | Instance Attributes vs Shared Class Attributes | 3729 / 7 | Python Lists & Dynamic Array Over-Allocation | d2_w3d1_c2 | 3 | 0 | w3d1_c2 |
| `py_w3d2_methods_types` | w3d2 (16) oi1 | Instance Methods, Class Methods (@classmethod), and Static Methods (@staticmethod) | 4004 / 7 | List Methods: append, insert, pop & Slice Assignment | d2_w3d2_c1 | 3 | 1 | w3d2_c1 |
| `py_w3d2_encapsulation_properties` | w3d2 (16) oi2 | Encapsulation and Managed Attributes with @property | 3915 / 7 | List Methods: append, insert, pop & Slice Assignment | d2_w3d2_c2 | 3 | 1 | w3d2_c2 |
| `py_w3d3_inheritance_super` | w3d3 (17) oi1 | Single Inheritance, Method Overriding, and super() | 4333 / 8 | Tuples & Memory Immutability Guarantees | d2_w3d3_c1 | 3 | 1 | w3d3_c1 |
| `py_w3d3_multiple_inheritance_mro` | w3d3 (17) oi2 | Multiple Inheritance and the C3 Method Resolution Order (MRO) | 3657 / 7 | Tuples & Memory Immutability Guarantees | d2_w3d3_c2 | 3 | 0 | w3d3_c2 |
| `py_w3d4_polymorphism_duck_typing` | w3d4 (18) oi1 | Polymorphism and Python's 'Duck Typing' Philosophy | 4326 / 8 | Sequence Unpacking & Extended Star Unpacking | d2_w3d4_c1 | 3 | 1 | w3d4_c1 |
| `py_w3d4_abstract_base_classes` | w3d4 (18) oi2 | Enforcing Interface Contracts with Abstract Base Classes (ABC) | 3590 / 7 | Sequence Unpacking & Extended Star Unpacking | d2_w3d4_c2 | 3 | 1 | w3d4_c2 |
| `py_w3d5_dunder_representations` | w3d5 (19) oi1 | String Representations: __str__ vs __repr__ | 3762 / 7 | Shallow Copies vs Deep Copies in Nested Collections | d2_w3d5_c1 | 3 | 1 | w3d5_c1 |
| `py_w3d5_dunder_operators` | w3d5 (19) oi2 | Operator Overloading (__add__, __eq__) and Container Protocols (__len__, __getitem__) | 3470 / 7 | Shallow Copies vs Deep Copies in Nested Collections | d2_w3d5_c2 | 3 | 1 | w3d5_c2 |
| `py_w3d6_oop_system_design` | w3d6 (20) oi1 | Composition Architecture and Domain Entity Modeling | 3294 / 6 | Namedtuples & Lightweight Record Structures | d2_w3d6_c1 | 3 | 1 | w3d6_c1 |
| `py_w3d7_weekly_recap` | w3d7 (21) oi1 | Week 3 Object-Oriented Architecture Synthesis | 878 / 2 | Weekly Consolidation: In-Memory Data Store | d2_w3d7_c1 | 3 | 1 | w3d7_c1 |
| `py_w4d1_file_io_basics` | w4d1 (22) oi1 | File Streams, Read/Write Modes, and Buffer Flushing | 3784 / 7 | Hash Functions & The __hash__ Protocol | d2_w4d1_c1 | 3 | 1 | w4d1_c1 |
| `py_w4d1_context_managers_with` | w4d1 (22) oi2 | Context Managers and Guaranteed Cleanup with 'with' | 3961 / 7 | Hash Functions & The __hash__ Protocol | d2_w4d1_c2 | 3 | 1 | w4d1_c2 |
| `py_w4d2_csv_parsing` | w4d2 (23) oi1 | Tabular Data Processing with the csv Module and DictReader | 3858 / 7 | Python Compact Dict Memory Layout & O(1) Lookups | d2_w4d2_c1 | 3 | 0 | w4d2_c1 |
| `py_w4d2_json_serialization` | w4d2 (23) oi2 | JSON Serialization and Parsing with the json Module | 3996 / 7 | Python Compact Dict Memory Layout & O(1) Lookups | d2_w4d2_c2 | 3 | 1 | w4d2_c2 |
| `py_w4d3_exception_handling` | w4d3 (24) oi1 | Defensive Architecture: try, except, else, and finally | 4742 / 8 | Dictionary Operations, Safe Access & View Objects | d2_w4d3_c1 | 3 | 1 | w4d3_c1 |
| `py_w4d3_custom_exceptions` | w4d3 (24) oi2 | Domain Exception Hierarchies and Exception Chaining (raise from) | 3761 / 7 | Dictionary Operations, Safe Access & View Objects | d2_w4d3_c2 | 3 | 1 | w4d3_c2 |
| `py_w4d4_comprehensions` | w4d4 (25) oi1 | List, Set, and Dictionary Comprehensions with Filtering | 3324 / 7 | collections.defaultdict & collections.Counter | d2_w4d4_c1 | 3 | 1 | w4d4_c1 |
| `py_w4d4_generators_yield` | w4d4 (25) oi2 | Lazy Evaluation and Memory-Efficient Generators with yield | 3446 / 7 | collections.defaultdict & collections.Counter | d2_w4d4_c2 | 3 | 1 | w4d4_c2 |
| `py_w4d5_first_class_functions` | w4d5 (26) oi1 | First-Class Functions and Higher-Order Abstraction | 3424 / 7 | Sets & Fast Membership Testing | d2_w4d5_c1 | 3 | 1 | w4d5_c1 |
| `py_w4d5_function_decorators` | w4d5 (26) oi2 | Function Decorators and the Wrapper Pattern (@decorator) | 3966 / 7 | Sets & Fast Membership Testing | d2_w4d5_c2 | 3 | 1 | w4d5_c2 |
| `py_w4d6_capstone_architecture` | w4d6 (27) oi1 | Capstone CLI Architecture: Model, Storage, and Command Routing | 3369 / 6 | Set Algebra: Union, Intersection, Difference & Symmetric Difference | d2_w4d6_c1 | 3 | 1 | w4d6_c1 |
| `py_w4d7_month1_checkpoint` | w4d7 (28) oi1 | Month 1 Foundations Synthesis and Technical Interview Mastery | 941 / 2 | Weekly Consolidation: Fast In-Memory Search Engine | d2_w4d7_c1 | 3 | 1 | w4d7_c1 |

### 3.1 Topic/day mismatch and coverage overlap

The draft sequence is an older curriculum plan simply placed on the wrong days by the current numbering: week 3 drafts teach OOP (classes, methods, encapsulation, inheritance/MRO, polymorphism/ABCs, dunder protocols, composition) and week 4 drafts teach file I/O, CSV/JSON, exceptions, comprehensions/generators, functions/decorators and a capstone - while their day titles are the current weeks 3-4 topics `Python Lists & Dynamic Array Over-Allocation`, `Hash Functions & The __hash__ Protocol`, etc. Those draft topics are now covered, in published form, elsewhere: OOP in `py_v2_w2d4-d5` and bare `w5-w7`; exceptions/file-I/O/serialization in `py_v2_w2d1-d2` and bare `w8-w9`; generators/decorators in `py_v2_w1d6` and bare `w5`/`w10`. Token-Jaccard against same-day published concepts is low (0.062-0.158 max per draft), i.e. they are not copies of their day mates - they are superseded lessons for other weeks.

### 3.2 Format vs the published `py_w1*` set

| Set | n | content_blocks chars (min-mean-max) | Blocks |
|---|---:|---|---|
| Published `py_w1*` (w1d1-3) | 7 | 1442 - 1562.6 - 1649 | 6: `[theory_deep_dive, points, example, common_mistakes, key_terms, summary]` (7/7) |
| Published `py_v2_w1/w2*` | 35 | 1690 - 1967.2 - 2459 | 6, same profile (35/35) |
| Drafts `py_w3*/py_w4*` non-recap | 22 | 3294 - 3799.0 - 4742 | 6-8, **points-first, no `theory_deep_dive`**: 17x `[points, example, program, visual, common_mistakes, key_terms, summary]`, 3x with a second `visual`, 2x without `visual` |
| Drafts recap (`py_w3d7_weekly_recap`, `py_w4d7_month1_checkpoint`) | 2 | 878 / 941 | 2: `[points, summary]` |
| Published same-day mates (`w*`/`d2_w*`, weeks 3-4 = 84 concepts; weeks 3-26 = 1008) | 84 / 1008 | 7746 - 8382.9 - 9135 (weeks 3-26 set, per unique title) | 6: `[theory_deep_dive, points, takeaway, example, visual, program]` |

So the drafts (~3.8k chars, points-first) match neither the published `py_w1`/`py_v2` format (theory-first, ~1.6-2.0k) nor their same-day published mates (~8.4k). They resemble the archived legacy `py_w*` generation (cf. archived `py_w1d4_loops_iteration`/`py_w2*`: points-first 7-block, ~2.7-3.8k, prerequisite = corresponding `d2_w*_c{n}`). All 24 drafts carry `estimated_minutes` 8-9, difficulty intermediate/advanced, version 1.

Note on the brief wording "compare against the 7 published `py_w1` concepts on overlapping days": there are **no shared day_ids** - `py_w1` published occupy week 1 days 1-3 (`day_id` 1-3), drafts occupy weeks 3-4 (`day_id` 15-28). Both comparisons are therefore reported: format vs `py_w1` (above) and same-day collisions vs the currently published week-3/4 set (§3.3). The `py_w1` insertion worked precisely because its days had no published core concepts at orders 1-3 (bare/`d2_` copies archived); the `py_w3/py_w4` drafts have no such free slots.

### 3.3 Order-index collisions if published as-is, and renumbering needed

**24/24 drafts collide.** Every draft sits at oi1 or oi2 on a day whose published set already occupies oi1, oi2, oi3 (both copies, §1.1) plus roadmap oi100. Each draft would land in a 3-way collision with `w{W}d{D}_c{N}` and `d2_w{W}d{D}_c{N}` at the same `(day_id, order_index)` - 24 collision groups (48 published concepts + 24 drafts). Even after the §8 dedup (one copy kept at oi1-3), all 24 would still collide with the kept copy.

Minimum renumbering to insert them in place *without* touching existing orders (existing oi1-3 + roadmap oi100 stay):

- Days 1-5 of weeks 3 and 4 (2 drafts each, 20 drafts): drafts -> **oi4 and oi5** (in current oi order).
- Day 6 and day 7 of weeks 3 and 4 (1 draft each, 4 drafts: `py_w3d6_oop_system_design`, `py_w3d7_weekly_recap`, `py_w4d6_capstone_architecture`, `py_w4d7_month1_checkpoint`): draft -> **oi4**.

**Renumbering alone is not a viable repair**, for three reasons: (1) prerequisite order would invert - each draft requires `d2_w{W}d{D}_c{N}` and is required by `w{W}d{D}_c{N}` (§3.4), so the draft would sit at oi4/5 *after* the concept that depends on it at oi1/2; (2) the week-3/4 day tasks (§3.4) already require the drafts at those same days, so renumbering does not reconcile task/day-topic mismatch; (3) topics duplicate published weeks 5-10 content (§3.1) - the correct home for any salvageable draft would be a re-slotting editorial project into those later weeks with fresh collision/prerequisite/task design, explicitly out of this scope. No renumbering is proposed in §8.

### 3.4 Prerequisites and task references (compatibility)

- **Draft prerequisites:** 24/24 point at the corresponding published `d2_` concept: `py_w{W}d{D}_*` (oi N) requires `d2_w{W}d{D}_c{N}`. All targets currently published.
- **Inbound to drafts:** 24/24 drafts are the prerequisite of exactly one **published** bare concept (`w{W}d{D}_c1` for oi1 drafts, `w{W}d{D}_c2` for oi2 drafts; day-7 recaps feed `w{W}d7_c1`). These are the only 24 published->draft prerequisite edges in the DB. If drafts were simply deleted/archived without rewiring, 24 published concepts would point at non-published/missing concepts.
- **Tasks:** 21 of 24 drafts are referenced by `day_tasks` - 14 tasks, one per week-3/4 day (`py_w3d1_task_bank_account` ... `py_w4d7_task_month1_capstone_audit`, Appendix C). The 3 unreferenced drafts are `py_w3d1_instance_vs_class_attr`, `py_w3d3_multiple_inheritance_mro`, `py_w4d2_csv_parsing`. Task titles match the *day* titles (e.g. `py_w3d1_task_bank_account` "Daily Challenge: Python Lists & Dynamic Array Over-Allocation") while requiring draft OOP concepts - the legacy layering is visible to task gating today, since these 14 tasks require draft-status concepts. Conversely, bare/`d2_` week-3/4 concepts have 0 task references.

**Classification 3: legacy + compatibility.** Legacy superseded curriculum generation, points-first format, `NEEDS HUMAN REVIEW`, wrong-day topics; compatibility because published prerequisites and published tasks already reference them. Not a genuine duplicate of same-day content.

## 4. The reviewed hold: `d3_w3d1_c1`

`d3_w3d1_c1` - Title: Running JavaScript in the browser and in Node - is the **only** `reviewed`-status concept in the DB (Domain 3, week 3, day 1, `day_id` 197, oi1, `estimated_minutes` 25, basic/essential/core, version 1, `reviewer_note` NULL, `shared_from_concept_id` NULL, updated 2026-12-11). Its day mates:

| ID | Title | Status | OI | content len / blocks | Prerequisites | QC | Task refs | Inbound |
|---|---|---|---:|---:|---|---:|---:|---|
| `d3_w3d1_c1` | Running JavaScript in the browser and in Node | reviewed | 1 | 3918 / 4 `theory_deep_dive, example, takeaway, program` | d3_w2d7_c3 | 2 | 1 | d3_w3d1_c2 |
| `d3_w3d1_c2` | Console.log | published | 2 | 6933 / 6 `theory_deep_dive, points, takeaway, example, visual, program` | d3_w3d1_c1 | 2 | 1 | d3_w3d1_c3 |
| `d3_w3d1_c3` | Let and const (avoid var) | published | 3 | 7519 / 6 `theory_deep_dive, points, takeaway, example, visual, program` | d3_w3d1_c2 | 2 | 1 | d3_w3d1_c4 |
| `d3_w3d1_c4` | Naming rules | published | 4 | 6977 / 6 `theory_deep_dive, points, takeaway, example, visual, program` | d3_w3d1_c3 | 2 | 0 | d3_w3d2_c1 |
| `roadmap_full_stack_developer_w3d1` | How websites are structured; request/response lifecycle | published | 100 | 1339 / 3 `theory_deep_dive, takeaway, common_mistakes` | - | 0 | 0 |  |

Findings:

- **Day mates `c2`-`c4` are all published** (`Console.log` oi2, `Let and const (avoid var)` oi3, `Naming rules` oi4), plus roadmap `roadmap_full_stack_developer_w3d1` at oi100. There is **no published order collision** at oi1 - publishing `c1` would fill the gap with no renumbering.
- **Structure gap vs mates:** `c1` has 4 blocks `[theory_deep_dive, example, takeaway, program]` (theory block JSON 2473 chars with keys incl. `formal_foundations`, `code_anatomy`, `failure_modes`, `tradeoffs_matrix`, `interview_qa`; example 760; takeaway 234; program 443) and 3918 chars total, vs mates' 6 blocks `[theory_deep_dive, points, takeaway, example, visual, program]` at 6933/7519/6977 chars. `c1` lacks the `points` and `visual` blocks its mates have, despite `visual_needed=1`, `visual_waived=0`, no waiver reason. Estimated minutes 25 vs mates 30/35/30.
- **Quick checks:** 2 (`quick_check_questions` ids 1669 oi1, 1670 oi2), matching mates' count of 2. Questions are generic templated stems ("what is the primary role of Running JavaScript in the browser and in Node?" / "What common production issue is directly mitigated by properly implementing ...?").
- **Prerequisites:** `["d3_w2d7_c3"]` - archived terminal of the week-2 set, the same starter pattern as Domains 1/2/4/5 (§5). Inbound: exactly 1, from published `d3_w3d1_c2` - the only published->reviewed prerequisite edge in the DB.
- **Tasks:** 1 referencing task, `task_w3d1` (id 200, "Day 15 Drill: Setup, variables and data types") requiring `["d3_w3d1_c1", "d3_w3d1_c2", "d3_w3d1_c3"]` - already wired as if `c1` were live.
- Its theory paragraphs are largely boilerplate that restates the day goal ("...allows developers to master running JavaScript in the browser and in Node; console.log; let and const (avoid var); naming rules; with architectural precision...") rather than teaching browser-vs-Node execution specifically - consistent with an editorial quality hold rather than a structural collision.

**Classification 4: editorial hold (+ compatibility).** Not a duplicate of any mate (distinct intro topic, unique slot). The hold is understandable on format/quality grounds (short, missing `points`/`visual`, generic QC/theory), but leaving it `reviewed` leaves published `c2` and published task `task_w3d1` gated on a non-published concept. Proposed handling is editorial completion first, then a publish decision - §8 R8-D. No R8 renumbering/dedup applies.

## 5. Archived concepts (257) - confirm stay archived

| Domain | Archived | Families | Weeks | Pattern / replacement now occupying those days |
|---|---:|---|---|---|
| 1 Java Developer | 27 | `d1_w*` 27 | w1: 6, w2: 21 | `d1_w1d6-d7_c1-3` + all `d1_w2*`; replaced by `java*` 27 published (w1d6-7: 6, w2: 21). `d1_w1d1-5` remain published. |
| 2 Python Developer | 100 | bare `w*` 42 + `d2_w*` 42 + legacy `py_w*` 16 | w1: 46, w2: 54 | Both copies of all 42 week-1/2 pairs archived (identical content within pair, §1.1 precedent) + 16 legacy `py_w*` (4 in w1d4-7, 12 in w2d1-7); replaced by published `py_w1*` (7) + `py_v2*` (35). |
| 3 Full Stack | 40 | `d3_w*` 40 | w1: 14, w2: 26 | `d3_w1d4-7_c1-3` + `d3_w1d4-5_c4` + `d3_w2*` (incl. `c4` on d1-5); replaced by `fs_*`/`fs_v*` published 33 in weeks 1-2 (plus kept `d3_w1d1-3`). |
| 4 Data Analyst | 48 | `d4_w*` 48 | w1: 22, w2: 26 | `d4_w1d2-7` (`c1-4`, `c1-3` on d7) + `d4_w2*`; replaced by `da_v2*` published at oi1-3 on those days. Note archived `c4` slots on w1d2-5/w2d1-5 have no published counterpart (slot retired, not replaced). `d4_w1d1_c1-4` remain published. |
| 5 Forward Deployed | 42 | `d5_w*` 42 | w1: 21, w2: 21 | All `d5_w1*`/`d5_w2*` replaced by `fde_*` 42 published. |
| 6-11 | 0 | - | - | No archived concepts. |

Cross-checks supporting "stay archived":

- **Scope:** all 257 are weeks 1-2 early-curriculum sets in Domains 1-5 only; every archived day/slot is now occupied by a published replacement concept (unarchiving would recreate same-slot collisions in most cases).
- **Tasks:** 0 `day_tasks.requires_concepts` references to any archived concept (257/257).
- **Quick checks:** retained on archived rows (69 concepts x1, 172 x2, 15 x3, and one anomaly `py_w1d7_weekly_recap` x15; total 473) - harmless while archived, and a precedent that QC rows are not deleted when a concept is archived (relevant to R8-A risk notes).
- **Prerequisite inbound:** 251 inbound edges total, overwhelmingly archived->archived chain links. Only 4 edges come from published concepts, all the same week-3 starter pattern: `d1_w3d1_c1 -> d1_w2d7_c3`, `d2_w3d1_c1 -> w2d7_c3` (bare), `d4_w3d1_c1 -> d4_w2d7_c3`, `d5_w3d1_c1 -> d5_w2d7_c3` (plus `d3_w3d1_c1` reviewed -> `d3_w2d7_c3`). Deleting archived terminals would break even these tolerated starter links; keeping them archived does not.
- Domain 2's 42 archived pairs are byte-identical within pair (same proof as §1.1: 42/42 identical content and title, 2 QC each, 0 task refs) - i.e. weeks 1-2 were already deduplicated by archiving **both** copies and publishing one replacement set. Weeks 3-26 are the inconsistent remainder.

**Classification 5: legacy. Confirm all 257 stay archived. No repair proposed** (full ID list in Appendix B for auditability).

## 6. Ordering collisions among published concepts

**504 collision groups involving 1008 published concepts - all in Domain 2, Domain 2 only.** Grouping published concepts by `(day_id, order_index)` with count > 1 yields exactly the §1.1 pairs: 24 weeks (3-26) x 7 days x 3 orders = 504 groups of 2, on 168 distinct days. Per week: 21 groups. No published collision exists in Domains 1, 3-11 (including Domain 2 weeks 1-2, where the 4 published concepts per day sit at unique oi1/2/3 + oi100-106).

Related non-published states (for completeness, not counted above): the 24 drafts would add 24 three-way groups if published as-is (§3.3); the reviewed `d3_w3d1_c1` at oi1 on `day_id` 197 has no published collision. Archived/archived same-slot overlaps (e.g. Domain 2 weeks 1-2 pairs, Domain 4 `c4` slots) do not affect published ordering.

**Classification 6: consequence of genuine duplicate (1a).** Resolved as a side effect of R8-A; no independent renumbering of published concepts is needed or proposed (kept copies retain oi1-3 and roadmap oi100-106).

## 7. Classification summary

| Item | Verdict | One-line basis |
|---|---|---|
| 1a D2 `w*`/`d2_w*` weeks 3-26 (504 pairs) | Genuine duplicate | Byte-identical content/title/QC, same slot, both published |
| 1b D2 `py_w1*` published (7) | Legitimate distinct | Unique slots w1d1-3, distinct topics, Jaccard <=0.233 vs mates; counterparts archived |
| 2a Roadmap title runs (all domains) | Legitimate repeat | Intended 4-5 day topic blocks, day-specific distinct bodies, oi100-106 |
| 2b Weekly/day-7 + short-title repeats (D3/D4) | Legitimate repeat | Fixed day-7 slots / revisited labels, all bodies distinct |
| 3 `py_w3*`/`py_w4*` drafts (24) | Legacy + compatibility | Superseded wrong-day topics, points-first format; 24 published prereq edges + 14 tasks point at them |
| 4 `d3_w3d1_c1` | Editorial hold (+ compatibility) | Short 4-block structure vs 6-block mates, generic content; published `c2`/task already depend on it |
| 5 Archived 257 | Legacy - stay archived | Weeks 1-2 superseded sets, 0 task refs, replacements published |
| 6 Published ordering collisions (504 groups) | Genuine-duplicate consequence | Exactly the 1a pairs, Domain 2 only |

## 8. Proposed repair scope (separate approval required - NOT executed)

Nothing below has been done. Each item needs its own explicit approval; R8-A and R8-B are interdependent and should be approved/executed together, R8-C is independent and trivial, R8-D is an editorial decision, R8-E is "no change". A DB backup and a dry-run count verification (§8.6) are preconditions for any of it. No item proposes deletion of rows.

### R8-A. Domain 2 dedup weeks 3-26: keep bare `w*`, archive `d2_w*` (504 concepts)

Exact scope:

1. `UPDATE concepts SET status to archived` for the 504 IDs `d2_w{W}d{D}_c{N}` (W=3..26, D=1..7, N=1..3; Appendix A gives the full enumerated pair list, right-hand ID of each pair). No title/content/order edits. Rows, QC rows (504x2 = 1008 quick checks) and historical prerequisites of archived rows are retained, following the archived-set precedent in §5 (archived concepts retain QC).
2. Rewrite the **504 bare prerequisites** to a single linear bare-only chain in published order (`w3d1_c1 -> w3d1_c2 -> w3d1_c3 -> w3d2_c1 -> ... -> w26d7_c3`): each bare concept's `prerequisites` becomes `[previous bare concept]`. This simultaneously removes (a) the 480 edges to own `d2_` twins and (b) the 24 edges to §3 drafts (R8-B). **Decision gate for the chain head:** `w3d1_c1` has no previous bare concept - propose `["w2d7_c3"]` (archived bare terminal), matching the Domains 1/4/5 starter pattern (`dX_w3d1_c1 -> dX_w2d7_c3` archived), vs `[]` if strict published-only prerequisites are preferred. Either is a one-row choice at approval time; do not leave it pointing at the draft or at `d2_w3d1_c1`.
3. No `day_tasks` changes in weeks 5-26 (462 references already point at bare IDs; `d2_` IDs have none). Weeks 3-4 task rewiring is R8-B.
4. No renumbering: kept bare concepts retain oi1-3, roadmap retains oi100-106. Published ordering collisions go 504 -> 0. Domain 2 published count goes 1232 -> 728 (504 bare + 42 `py_*` weeks 1-2 + 182 roadmap), matching the 728 pattern of Domains 6-10 in total (composition differs by design of weeks 1-2).

Why keep bare `w*` and not `d2_w*`: bare copies carry all 462 task references (weeks 5-26); `d2_` copies carry none. Keeping `d2_` instead would additionally require rewriting 462 task references on top of a 503-edge prerequisite rewrite. Content/QC/metadata are identical, so there is no content loss either way. Naming-consistency with other domains (`d2_` prefix) is the only argument for `d2_`, and it is outweighed by task churn.

Risks: (i) prerequisite-chain semantics change from alternating-copy chain to bare-only chain - any completion/gating logic must be re-verified end-to-end (first/last concepts, day boundaries, week boundaries); (ii) orphaned QC rows on archived `d2_` concepts (1008) - expected harmless by precedent, but verify no published-serving query joins QC without a status filter; (iii) student-progress references - at snapshot time `student_concept_progress` (5 rows total), `concept_understanding_records` (36 rows) and `understanding_attempt_history` (10 rows) contain **zero** rows for any bare/`d2_` Domain 2 ID, but this **must be rechecked at execution time** (also `checkpoint_attempts.weak_concepts` free text) because usage may have grown; (iv) any external/deep links to `d2_` IDs would land on archived content - frontend behaviour for archived-by-direct-link must be confirmed; (v) if Pilot/Main sync mirrors concept lists, this is a Main-only change per this scope and sync consequences need a separate coordination decision. Rollback: status flip back + prerequisite snapshot restore from backup.

### R8-B. Domain 2 drafts weeks 3-4: rewire off drafts, then archive drafts (24 concepts) - do not publish/renumber

Exact scope (do together with R8-A step 2):

1. Concept prerequisites: covered by R8-A step 2 (the 24 bare edges to drafts are replaced by bare-chain predecessors). No other concept points at a draft (24/24 inbound are those bare edges).
2. Tasks: in the 14 week-3/4 `day_tasks` rows (Appendix C), replace each draft ID in `requires_concepts` with the **same-slot kept bare concept** (`py_w{W}d{D}_*` at oi N -> `w{W}d{D}_c{N}`), preserving list arity/order. Affected references: 21 (3 drafts are unreferenced: `py_w3d1_instance_vs_class_attr`, `py_w3d3_multiple_inheritance_mro`, `py_w4d2_csv_parsing`). Result: every week-3/4 task requires that day's bare topics, matching its title.
3. Then `UPDATE concepts SET status to archived` for the 24 draft IDs (§3 table). Their QC rows (24x3 = 72) remain attached to archived rows per precedent. **Do not** publish them, renumber them (§3.3: in-place renumbering to oi4/5 inverts prerequisite order and keeps wrong-day topics), or move them to later weeks under R8 (salvage/re-slotting into weeks 5-10 would be a new editorial project with its own dedup analysis against the published topics listed in §3.1).

Alternative considered: leave drafts as `draft` after rewiring (smaller change). Rejected as the recommendation because `draft` rows embedded in a formerly-live chain invite accidental publication into colliding slots; `archived` matches how every other superseded generation in this DB is held (§5). Either way, rewiring (steps 1-2) is the substantive repair and must not be skipped.

Risks: (i) week-3/4 tasks will newly require bare `c1/c2/c3` concepts that currently have 0 task references - verify task-gating UX for days 1-7 of weeks 3-4 after rewiring; (ii) any in-progress student attempts snapshot-referencing draft IDs (check `student_attempt_task_snapshots` / task attempt tables at execution time; at snapshot, `day_tasks` is the only referencing surface found); (iii) editorial may judge some draft content worth salvaging - archiving (not deleting) preserves that option.

### R8-C. Single missing prerequisite edge (independent, one row)

`py_v2_w1d4_lists` (published, w1d4 oi1) currently requires `py_w1d3_default_keyword_args`, which exists nowhere in the DB. Proposed exact change: replace with `["py_v2_w1d3_scope_params"]` (published, w1d3 oi3 - the immediate predecessor in published sequence; `py_w1d3_functions_def` at oi2 is the alternative if the intended predecessor was the last `py_w1` concept). This is the only missing-target prerequisite edge among all 8200 published concepts. Risk: negligible; verify the intended predecessor pedagogically at approval. (Separate editorial note, not R8 scope: `py_w1d3_functions_def` and all `py_v2` concepts have 0 quick checks.)

### R8-D. Editorial hold `d3_w3d1_c1`: complete editorially first, publish decision separate (no R8 status flip)

Exact proposed scope: (1) editorial completion to mate format - add the missing `points` and `visual` blocks (6-block profile `[theory_deep_dive, points, takeaway, example, visual, program]`), expand/verify body to mate scale (~7k chars), replace generic theory/QC stems with browser-vs-Node-specific content, satisfy or formally waive `visual_needed` (currently needed, not waived); (2) only after editorial sign-off, flip `reviewed -> published` in a separately approved change. No renumbering (oi1 free), no prerequisite change needed (`d3_w2d7_c3` archived starter matches Domains 1/4/5 pattern), task `task_w3d1` already requires `c1-c3`. Risks if published as-is without (1): students get the shortest, visually incomplete concept as the gateway to three published mates, and the generic QC (ids 1669-1670) becomes live. Risk of continued hold: published `c2` + task remain gated on a non-published concept - accepted while editorial work is pending, but it should be a tracked decision, not indefinite drift.

### R8-E. No-change items

- Roadmap title runs (2a) and Domain 3/4 weekly/day-7 title reuse (2b): no change.
- Archived 257 (§5): no change; do not delete archived starter terminals (`*_w2d7_c3` in Domains 1-5) referenced by week-3 openers.
- Published `py_w1*` 7 (§1.3): no change under R8 except R8-C downstream edge.

### 8.6 Preconditions and post-change verification (for whichever items are approved)

Preconditions: full DB backup; re-run the student-reference checks named in R8-A/R8-B risks against current data; confirm archived-by-direct-link frontend behaviour; confirm no service/Pilot sync will auto-republish archived rows (coordinate separately - out of scope here).

Post-change checks with expected values (R8-A+B executed): published `(day_id, order_index)` collision groups = 0 (was 504); Domain 2 published = 728 (was 1232), Domain 2 archived = 628 (was 100; +504 archived `d2_` copies under R8-A + 24 archived drafts under R8-B), draft = 0 (was 24); published->draft prerequisite edges = 0 (was 24); published->missing prerequisite edges = 0 after R8-C (was 1); `day_tasks` references to draft/`d2_` IDs in Domain 2 = 0; spot-check weeks 3, 4, 26 day rendering (4 published concepts/day: oi1, oi2, oi3, oi100).

## Appendix A. Domain 2 genuine-duplicate pairs (504) - bare ID / `d2_` ID

Each row: `w{W}d{D}_c{N}` and `d2_w{W}d{D}_c{N}` are both published, same day/order/title, byte-identical `content_blocks`.

| Week | Day | OI | Bare ID | d2_ ID | Title | content len |
|---:|---:|---:|---|---|---|---:|
| 3 | 1 | 1 | `w3d1_c1` | `d2_w3d1_c1` | PyListObject Internal Representation | 8053 |
| 3 | 1 | 2 | `w3d1_c2` | `d2_w3d1_c2` | Amortized O(1) Growth & Over-Allocation Formula | 8350 |
| 3 | 1 | 3 | `w3d1_c3` | `d2_w3d1_c3` | Memory Overhead of Heterogeneous Arrays | 8140 |
| 3 | 2 | 1 | `w3d2_c1` | `d2_w3d2_c1` | O(1) append/pop vs O(N) insert/remove | 8104 |
| 3 | 2 | 2 | `w3d2_c2` | `d2_w3d2_c2` | List Slice Assignment Mechanics | 7942 |
| 3 | 2 | 3 | `w3d2_c3` | `d2_w3d2_c3` | In-Place Operations (sort()) vs Return Copies (sorted()) | 8617 |
| 3 | 3 | 1 | `w3d3_c1` | `d2_w3d3_c1` | PyTupleObject Allocation & Freelists | 8044 |
| 3 | 3 | 2 | `w3d3_c2` | `d2_w3d3_c2` | Tuple Memory Optimization vs Lists | 7990 |
| 3 | 3 | 3 | `w3d3_c3` | `d2_w3d3_c3` | Immutability vs Object Mutability inside Tuples | 8375 |
| 3 | 4 | 1 | `w3d4_c1` | `d2_w3d4_c1` | Basic Sequence Unpacking Rules | 7891 |
| 3 | 4 | 2 | `w3d4_c2` | `d2_w3d4_c2` | Extended Star Unpacking (*args, *rest) | 8123 |
| 3 | 4 | 3 | `w3d4_c3` | `d2_w3d4_c3` | Swapping Variables without Temporary Storage | 8303 |
| 3 | 5 | 1 | `w3d5_c1` | `d2_w3d5_c1` | Pointer Duplication in Shallow Copies | 8121 |
| 3 | 5 | 2 | `w3d5_c2` | `d2_w3d5_c2` | Recursive Allocation in copy.deepcopy() | 8179 |
| 3 | 5 | 3 | `w3d5_c3` | `d2_w3d5_c3` | Circular Reference Handling in Deep Copies | 8266 |
| 3 | 6 | 1 | `w3d6_c1` | `d2_w3d6_c1` | collections.namedtuple Syntax & Field Access | 8294 |
| 3 | 6 | 2 | `w3d6_c2` | `d2_w3d6_c2` | Memory Footprint: Namedtuple vs Dict | 8058 |
| 3 | 6 | 3 | `w3d6_c3` | `d2_w3d6_c3` | typing.NamedTuple with Type Annotations | 8093 |
| 3 | 7 | 1 | `w3d7_c1` | `d2_w3d7_c1` | Index-Based Lookup Structures in Memory | 8078 |
| 3 | 7 | 2 | `w3d7_c2` | `d2_w3d7_c2` | Batch Record Filtering & Sorting | 7949 |
| 3 | 7 | 3 | `w3d7_c3` | `d2_w3d7_c3` | Immutable Transaction Auditing | 7891 |
| 4 | 1 | 1 | `w4d1_c1` | `d2_w4d1_c1` | The __hash__ and __eq__ Contract | 7935 |
| 4 | 1 | 2 | `w4d1_c2` | `d2_w4d1_c2` | Why Mutable Types (list, dict, set) Lack __hash__ | 8394 |
| 4 | 1 | 3 | `w4d1_c3` | `d2_w4d1_c3` | Creating Hashable Custom Classes | 7935 |
| 4 | 2 | 1 | `w4d2_c1` | `d2_w4d2_c1` | Sparse Index Array & Compact Entries Array | 8235 |
| 4 | 2 | 2 | `w4d2_c2` | `d2_w4d2_c2` | O(1) Average Lookup, Insert, and Delete | 8154 |
| 4 | 2 | 3 | `w4d2_c3` | `d2_w4d2_c3` | Collision Resolution via Perturbation Probing | 8316 |
| 4 | 3 | 1 | `w4d3_c1` | `d2_w4d3_c1` | Safe Key Retrieval with dict.get() & default | 8292 |
| 4 | 3 | 2 | `w4d3_c2` | `d2_w4d3_c2` | Dynamic Key/Value/Item Views & Set Operations | 8319 |
| 4 | 3 | 3 | `w4d3_c3` | `d2_w4d3_c3` | Dictionary Merging with the Pipe (/) Operator | 8319 |
| 4 | 4 | 1 | `w4d4_c1` | `d2_w4d4_c1` | Grouping Operations with collections.defaultdict | 8388 |
| 4 | 4 | 2 | `w4d4_c2` | `d2_w4d4_c2` | Frequency Counting with collections.Counter | 8253 |
| 4 | 4 | 3 | `w4d4_c3` | `d2_w4d4_c3` | Counter Mathematics: Union, Intersection & Most Common | 8550 |
| 4 | 5 | 1 | `w4d5_c1` | `d2_w4d5_c1` | Set Internal Storage Architecture | 7940 |
| 4 | 5 | 2 | `w4d5_c2` | `d2_w4d5_c2` | O(1) in Operator vs O(N) List Lookup | 8015 |
| 4 | 5 | 3 | `w4d5_c3` | `d2_w4d5_c3` | Fast Sequence Deduplication Techniques | 8080 |
| 4 | 6 | 1 | `w4d6_c1` | `d2_w4d6_c1` | Mathematical Set Union & Intersection | 8167 |
| 4 | 6 | 2 | `w4d6_c2` | `d2_w4d6_c2` | Set Difference & Symmetric Difference | 8167 |
| 4 | 6 | 3 | `w4d6_c3` | `d2_w4d6_c3` | Subset, Superset & Disjoint Testing | 8391 |
| 4 | 7 | 1 | `w4d7_c1` | `d2_w4d7_c1` | Inverted Index Architecture for Fast Text Retrieval | 8436 |
| 4 | 7 | 2 | `w4d7_c2` | `d2_w4d7_c2` | Tokenization & Frequency Weighting | 8015 |
| 4 | 7 | 3 | `w4d7_c3` | `d2_w4d7_c3` | Multi-Term Intersection Queries | 7944 |
| 5 | 1 | 1 | `w5d1_c1` | `d2_w5d1_c1` | Local vs Enclosing vs Global vs Built-in (LEGB) | 8363 |
| 5 | 1 | 2 | `w5d1_c2` | `d2_w5d1_c2` | The global Keyword & Scope Mutation | 8015 |
| 5 | 1 | 3 | `w5d1_c3` | `d2_w5d1_c3` | The nonlocal Keyword & Closure State | 8044 |
| 5 | 2 | 1 | `w5d2_c1` | `d2_w5d2_c1` | Functions as First-Class Citizens in Python | 8266 |
| 5 | 2 | 2 | `w5d2_c2` | `d2_w5d2_c2` | Higher-Order Functions: map(), filter(), and reduce() | 8556 |
| 5 | 2 | 3 | `w5d2_c3` | `d2_w5d2_c3` | Anonymous Functions with lambda Expressions | 8202 |
| 5 | 3 | 1 | `w5d3_c1` | `d2_w5d3_c1` | Closure Mechanics & Function Factories | 8120 |
| 5 | 3 | 2 | `w5d3_c2` | `d2_w5d3_c2` | Inspection via fn.__closure__ and cell_contents | 8381 |
| 5 | 3 | 3 | `w5d3_c3` | `d2_w5d3_c3` | Preserving State without Classes | 7946 |
| 5 | 4 | 1 | `w5d4_c1` | `d2_w5d4_c1` | The @decorator Syntax & Wrapper Mechanics | 8504 |
| 5 | 4 | 2 | `w5d4_c2` | `d2_w5d4_c2` | Passing *args and **kwargs through Wrappers | 8558 |
| 5 | 4 | 3 | `w5d4_c3` | `d2_w5d4_c3` | Preserving Metadata with functools.wraps | 8477 |
| 5 | 5 | 1 | `w5d5_c1` | `d2_w5d5_c1` | Triple-Nested Functions for Parameterized Decorators | 8816 |
| 5 | 5 | 2 | `w5d5_c2` | `d2_w5d5_c2` | Configurable Retry Decorator Architecture | 8519 |
| 5 | 5 | 3 | `w5d5_c3` | `d2_w5d5_c3` | Dynamic Rate Limiting Decorators | 8276 |
| 5 | 6 | 1 | `w5d6_c1` | `d2_w5d6_c1` | Memoization with functools.lru_cache & cache | 8228 |
| 5 | 6 | 2 | `w5d6_c2` | `d2_w5d6_c2` | Partial Function Application with functools.partial | 8417 |
| 5 | 6 | 3 | `w5d6_c3` | `d2_w5d6_c3` | Function Overloading with functools.singledispatch | 8390 |
| 5 | 7 | 1 | `w5d7_c1` | `d2_w5d7_c1` | Composable Decorator Stacks | 8181 |
| 5 | 7 | 2 | `w5d7_c2` | `d2_w5d7_c2` | Structured Log Serialization in Wrappers | 8170 |
| 5 | 7 | 3 | `w5d7_c3` | `d2_w5d7_c3` | Performance Benchmarking of Decorated Calls | 8317 |
| 6 | 1 | 1 | `w6d1_c1` | `d2_w6d1_c1` | The class Statement & Type Creation | 8048 |
| 6 | 1 | 2 | `w6d1_c2` | `d2_w6d1_c2` | Instance Instantiation via __new__ and __init__ | 8396 |
| 6 | 1 | 3 | `w6d1_c3` | `d2_w6d1_c3` | The Explicit self Reference Convention | 8135 |
| 6 | 2 | 1 | `w6d2_c1` | `d2_w6d2_c1` | Instance __dict__ vs Class __dict__ | 8055 |
| 6 | 2 | 2 | `w6d2_c2` | `d2_w6d2_c2` | Attribute Lookup Hierarchy (Instance -> Class -> MRO) | 8541 |
| 6 | 2 | 3 | `w6d2_c3` | `d2_w6d2_c3` | Class Variables for Shared Constants | 8082 |
| 6 | 3 | 1 | `w6d3_c1` | `d2_w6d3_c1` | How __slots__ Replaces Instance __dict__ | 8139 |
| 6 | 3 | 2 | `w6d3_c2` | `d2_w6d3_c2` | Memory Footprint Reduction on Large Collections | 8288 |
| 6 | 3 | 3 | `w6d3_c3` | `d2_w6d3_c3` | Tradeoffs: Inability to Add Dynamic Attributes | 8261 |
| 6 | 4 | 1 | `w6d4_c1` | `d2_w6d4_c1` | @classmethod Mechanics & cls Parameter | 8166 |
| 6 | 4 | 2 | `w6d4_c2` | `d2_w6d4_c2` | Factory Patterns & Alternate Constructors | 8253 |
| 6 | 4 | 3 | `w6d4_c3` | `d2_w6d4_c3` | @staticmethod for Encapsulated Utility Logic | 8340 |
| 6 | 5 | 1 | `w6d5_c1` | `d2_w6d5_c1` | Private Conventions (_single_leading_underscore) | 8720 |
| 6 | 5 | 2 | `w6d5_c2` | `d2_w6d5_c2` | Name Mangling (__double_leading_underscore) | 8585 |
| 6 | 5 | 3 | `w6d5_c3` | `d2_w6d5_c3` | Pythonic Getters & Setters with @property | 8531 |
| 6 | 6 | 1 | `w6d6_c1` | `d2_w6d6_c1` | @dataclass Decorator & Generated Methods | 8499 |
| 6 | 6 | 2 | `w6d6_c2` | `d2_w6d6_c2` | Frozen Dataclasses for Immutability & Hashing | 8316 |
| 6 | 6 | 3 | `w6d6_c3` | `d2_w6d6_c3` | Field Configuration (default_factory, repr, compare) | 8533 |
| 6 | 7 | 1 | `w6d7_c1` | `d2_w6d7_c1` | Financial Invariant Enforcement in Properties | 8335 |
| 6 | 7 | 2 | `w6d7_c2` | `d2_w6d7_c2` | Transaction History Auditing | 7834 |
| 6 | 7 | 3 | `w6d7_c3` | `d2_w6d7_c3` | Class-Level Account Registry Tracking | 8104 |
| 7 | 1 | 1 | `w7d1_c1` | `d2_w7d1_c1` | Subclassing Syntax & Code Reusability | 8086 |
| 7 | 1 | 2 | `w7d1_c2` | `d2_w7d1_c2` | Method Overriding & Polymorphic Calls | 8086 |
| 7 | 1 | 3 | `w7d1_c3` | `d2_w7d1_c3` | The super() Proxy Object Mechanics | 7999 |
| 7 | 2 | 1 | `w7d2_c1` | `d2_w7d2_c1` | Diamond Inheritance Challenges | 7907 |
| 7 | 2 | 2 | `w7d2_c2` | `d2_w7d2_c2` | The C3 Linearization Algorithm | 7907 |
| 7 | 2 | 3 | `w7d2_c3` | `d2_w7d2_c3` | Inspecting Cls.__mro__ and cls.mro() | 8081 |
| 7 | 3 | 1 | `w7d3_c1` | `d2_w7d3_c1` | Cooperative Calls in Multiple Inheritance | 8145 |
| 7 | 3 | 2 | `w7d3_c2` | `d2_w7d3_c2` | Handling Differing Arguments with **kwargs in super() | 8469 |
| 7 | 3 | 3 | `w7d3_c3` | `d2_w7d3_c3` | Preventing Skipped Base Class Initializers | 8172 |
| 7 | 4 | 1 | `w7d4_c1` | `d2_w7d4_c1` | The @abstractmethod Decorator | 8189 |
| 7 | 4 | 2 | `w7d4_c2` | `d2_w7d4_c2` | Enforcing Interface Contracts at Instantiation Time | 8495 |
| 7 | 4 | 3 | `w7d4_c3` | `d2_w7d4_c3` | Virtual Subclasses with abc.ABC.register() | 8172 |
| 7 | 5 | 1 | `w7d5_c1` | `d2_w7d5_c1` | The Philosophy of Duck Typing in Python | 8120 |
| 7 | 5 | 2 | `w7d5_c2` | `d2_w7d5_c2` | Runtime vs Static Type Checking | 7904 |
| 7 | 5 | 3 | `w7d5_c3` | `d2_w7d5_c3` | typing.Protocol & Structural Subtyping | 8093 |
| 7 | 6 | 1 | `w7d6_c1` | `d2_w7d6_c1` | Developer Representation (__repr__) vs User String (__str__) | 8806 |
| 7 | 6 | 2 | `w7d6_c2` | `d2_w7d6_c2` | Object Equality (__eq__) & Hashing Consistency | 8385 |
| 7 | 6 | 3 | `w7d6_c3` | `d2_w7d6_c3` | functools.total_ordering for Complete Comparisons | 8487 |
| 7 | 7 | 1 | `w7d7_c1` | `d2_w7d7_c1` | Plugin Discovery & Dynamic Registration | 8167 |
| 7 | 7 | 2 | `w7d7_c2` | `d2_w7d7_c2` | Protocol Verification at Load Time | 8022 |
| 7 | 7 | 3 | `w7d7_c3` | `d2_w7d7_c3` | Polymorphic Command Dispatcher | 7906 |
| 8 | 1 | 1 | `w8d1_c1` | `d2_w8d1_c1` | The Python Exception Class Hierarchy | 8072 |
| 8 | 1 | 2 | `w8d1_c2` | `d2_w8d1_c2` | Catching Specific Exceptions vs Bare except: | 8308 |
| 8 | 1 | 3 | `w8d1_c3` | `d2_w8d1_c3` | Handling Multiple Exception Types in One Block | 8366 |
| 8 | 2 | 1 | `w8d2_c1` | `d2_w8d2_c1` | The try-else Clause for Success-Only Logic | 8248 |
| 8 | 2 | 2 | `w8d2_c2` | `d2_w8d2_c2` | The finally Clause & Guaranteed Execution | 8219 |
| 8 | 2 | 3 | `w8d2_c3` | `d2_w8d2_c3` | Interaction Between return and finally | 8132 |
| 8 | 3 | 1 | `w8d3_c1` | `d2_w8d3_c1` | Subclassing Exception for Domain Errors | 8144 |
| 8 | 3 | 2 | `w8d3_c2` | `d2_w8d3_c2` | Attaching Metadata & Error Codes to Exceptions | 8346 |
| 8 | 3 | 3 | `w8d3_c3` | `d2_w8d3_c3` | PEP 3134 Exception Chaining (raise ... from ...) | 8404 |
| 8 | 4 | 1 | `w8d4_c1` | `d2_w8d4_c1` | Inspecting Active Exceptions with sys.exc_info() | 8339 |
| 8 | 4 | 2 | `w8d4_c2` | `d2_w8d4_c2` | Formatting Stack Traces with traceback.format_exc() | 8420 |
| 8 | 4 | 3 | `w8d4_c3` | `d2_w8d4_c3` | Logging Exceptions with logger.exception() | 8177 |
| 8 | 5 | 1 | `w8d5_c1` | `d2_w8d5_c1` | The __enter__ Method & Target Variable Binding | 8315 |
| 8 | 5 | 2 | `w8d5_c2` | `d2_w8d5_c2` | The __exit__ Method & Exception Suppression Semantics | 8489 |
| 8 | 5 | 3 | `w8d5_c3` | `d2_w8d5_c3` | Deterministic Cleanup of Files, Sockets, and Locks | 8413 |
| 8 | 6 | 1 | `w8d6_c1` | `d2_w8d6_c1` | Generator Context Managers with @contextlib.contextmanager | 8662 |
| 8 | 6 | 2 | `w8d6_c2` | `d2_w8d6_c2` | The try-yield-finally Context Pattern | 8095 |
| 8 | 6 | 3 | `w8d6_c3` | `d2_w8d6_c3` | Dynamic Resource Management with contextlib.ExitStack | 8483 |
| 8 | 7 | 1 | `w8d7_c1` | `d2_w8d7_c1` | Transactional Begin-Commit-Rollback Protocol | 8309 |
| 8 | 7 | 2 | `w8d7_c2` | `d2_w8d7_c2` | Exception Interception & Selective Re-Raising | 8337 |
| 8 | 7 | 3 | `w8d7_c3` | `d2_w8d7_c3` | State Snapshotting & Rollback Verification | 8251 |
| 9 | 1 | 1 | `w9d1_c1` | `d2_w9d1_c1` | pathlib.Path Object Architecture vs os.path | 8275 |
| 9 | 1 | 2 | `w9d1_c2` | `d2_w9d1_c2` | Path Traversal, Globbing, and Pattern Matching | 8361 |
| 9 | 1 | 3 | `w9d1_c3` | `d2_w9d1_c3` | Cross-Platform Path Separator Normalization | 8274 |
| 9 | 2 | 1 | `w9d2_c1` | `d2_w9d2_c1` | Text Mode vs Binary Mode Streams | 7964 |
| 9 | 2 | 2 | `w9d2_c2` | `d2_w9d2_c2` | Memory-Efficient Line-by-Line Iteration | 8182 |
| 9 | 2 | 3 | `w9d2_c3` | `d2_w9d2_c3` | UTF-8 BOM, Encodings & error Handling Strategies | 8428 |
| 9 | 3 | 1 | `w9d3_c1` | `d2_w9d3_c1` | Reading and Writing Raw Bytes (bytes & bytearray) | 8377 |
| 9 | 3 | 2 | `w9d3_c2` | `d2_w9d3_c2` | Packing Structs with struct.pack() and unpack() | 8276 |
| 9 | 3 | 3 | `w9d3_c3` | `d2_w9d3_c3` | Endianness & Format Strings for Binary Protocols | 8377 |
| 9 | 4 | 1 | `w9d4_c1` | `d2_w9d4_c1` | json.dumps() vs json.dump() & File Writing | 8206 |
| 9 | 4 | 2 | `w9d4_c2` | `d2_w9d4_c2` | Custom JSONEncoders & default Hook Functions | 8264 |
| 9 | 4 | 3 | `w9d4_c3` | `d2_w9d4_c3` | Safe Parsing with json.loads() & Object Hook | 8199 |
| 9 | 5 | 1 | `w9d5_c1` | `d2_w9d5_c1` | csv.reader vs csv.DictReader for Header Access | 8352 |
| 9 | 5 | 2 | `w9d5_c2` | `d2_w9d5_c2` | Dialects, Delimiters, Quoting & Escaping | 8190 |
| 9 | 5 | 3 | `w9d5_c3` | `d2_w9d5_c3` | Writing Valid CSV Files with csv.DictWriter | 8271 |
| 9 | 6 | 1 | `w9d6_c1` | `d2_w9d6_c1` | The Pickle Protocol & Object Graph Serialization | 8340 |
| 9 | 6 | 2 | `w9d6_c2` | `d2_w9d6_c2` | Arbitrary Code Execution Hazards of pickle.loads() | 8393 |
| 9 | 6 | 3 | `w9d6_c3` | `d2_w9d6_c3` | Safe Serialization Formats: JSON, MessagePack, Protobuf | 8528 |
| 9 | 7 | 1 | `w9d7_c1` | `d2_w9d7_c1` | Streaming File Ingestion with Low Memory Footprint | 8438 |
| 9 | 7 | 2 | `w9d7_c2` | `d2_w9d7_c2` | Data Validation & Schema Normalization | 8123 |
| 9 | 7 | 3 | `w9d7_c3` | `d2_w9d7_c3` | Atomic File Replacement & Compression | 8124 |
| 10 | 1 | 1 | `w10d1_c1` | `d2_w10d1_c1` | The __iter__ and __next__ Methods | 7970 |
| 10 | 1 | 2 | `w10d1_c2` | `d2_w10d1_c2` | The StopIteration Exception & For-Loop Termination | 8464 |
| 10 | 1 | 3 | `w10d1_c3` | `d2_w10d1_c3` | Distinguishing Iterables from Iterators | 8144 |
| 10 | 2 | 1 | `w10d2_c1` | `d2_w10d2_c1` | How yield Suspends Frame Execution | 7998 |
| 10 | 2 | 2 | `w10d2_c2` | `d2_w10d2_c2` | Generator Object Lifecycle & Memory Efficiency | 8327 |
| 10 | 2 | 3 | `w10d2_c3` | `d2_w10d2_c3` | Streaming Large Datasets with Generators | 8158 |
| 10 | 3 | 1 | `w10d3_c1` | `d2_w10d3_c1` | Generator Expression Syntax (x for x in data) | 8303 |
| 10 | 3 | 2 | `w10d3_c2` | `d2_w10d3_c2` | Memory Profiling: Generator vs List Comprehension | 8417 |
| 10 | 3 | 3 | `w10d3_c3` | `d2_w10d3_c3` | Chaining Generator Expressions for Pipelining | 8303 |
| 10 | 4 | 1 | `w10d4_c1` | `d2_w10d4_c1` | Sending Values into Generators via yield Expressions | 8510 |
| 10 | 4 | 2 | `w10d4_c2` | `d2_w10d4_c2` | Injecting Exceptions with generator.throw() | 8267 |
| 10 | 4 | 3 | `w10d4_c3` | `d2_w10d4_c3` | Graceful Generator Cleanup with generator.close() | 8429 |
| 10 | 5 | 1 | `w10d5_c1` | `d2_w10d5_c1` | Flattening Nested Iterables with yield from | 8219 |
| 10 | 5 | 2 | `w10d5_c2` | `d2_w10d5_c2` | Bidirectional Value and Exception Passing | 8165 |
| 10 | 5 | 3 | `w10d5_c3` | `d2_w10d5_c3` | Returning Values from Subgenerators | 8003 |
| 10 | 6 | 1 | `w10d6_c1` | `d2_w10d6_c1` | Infinite Iterators: count(), cycle(), repeat() | 8301 |
| 10 | 6 | 2 | `w10d6_c2` | `d2_w10d6_c2` | Terminating Iterators: islice(), chain(), groupby() | 8445 |
| 10 | 6 | 3 | `w10d6_c3` | `d2_w10d6_c3` | Combinatoric Generators: product(), permutations(), combinations() | 8885 |
| 10 | 7 | 1 | `w10d7_c1` | `d2_w10d7_c1` | Lazy Pipeline Architecture with Composable Stages | 8415 |
| 10 | 7 | 2 | `w10d7_c2` | `d2_w10d7_c2` | Zero-Memory Accumulation during Processing | 8294 |
| 10 | 7 | 3 | `w10d7_c3` | `d2_w10d7_c3` | Real-Time Sliding Window Aggregations | 8143 |
| 11 | 1 | 1 | `w11d1_c1` | `d2_w11d1_c1` | Entities, Attributes, and Relationships (1:1, 1:N, N:M) | 8999 |
| 11 | 1 | 2 | `w11d1_c2` | `d2_w11d1_c2` | First, Second, and Third Normal Forms (1NF, 2NF, 3NF) | 8935 |
| 11 | 1 | 3 | `w11d1_c3` | `d2_w11d1_c3` | Junction Tables for Many-to-Many Relationships | 8711 |
| 11 | 2 | 1 | `w11d2_c1` | `d2_w11d2_c1` | CREATE TABLE Syntax & Column Data Types | 8481 |
| 11 | 2 | 2 | `w11d2_c2` | `d2_w11d2_c2` | PRIMARY KEY & Auto-Incrementing Identifiers | 8609 |
| 11 | 2 | 3 | `w11d2_c3` | `d2_w11d2_c3` | FOREIGN KEY Constraints & Cascading Actions | 8609 |
| 11 | 3 | 1 | `w11d3_c1` | `d2_w11d3_c1` | Establishing Database Connections & In-Memory Databases | 8973 |
| 11 | 3 | 2 | `w11d3_c2` | `d2_w11d3_c2` | Cursor Lifecycle: execute(), fetchone(), fetchall() | 8829 |
| 11 | 3 | 3 | `w11d3_c3` | `d2_w11d3_c3` | Row Factories (sqlite3.Row) for Dictionary-Like Access | 8887 |
| 11 | 4 | 1 | `w11d4_c1` | `d2_w11d4_c1` | Anatomy of an SQL Injection Attack | 8260 |
| 11 | 4 | 2 | `w11d4_c2` | `d2_w11d4_c2` | Safe Parameterized Queries with ? and :name Placeholders | 8920 |
| 11 | 4 | 3 | `w11d4_c3` | `d2_w11d4_c3` | Separation of Query Structure from User Data | 8560 |
| 11 | 5 | 1 | `w11d5_c1` | `d2_w11d5_c1` | The Role of Database Schema Migrations | 8385 |
| 11 | 5 | 2 | `w11d5_c2` | `d2_w11d5_c2` | Version-Tracking Tables (schema_version) | 8445 |
| 11 | 5 | 3 | `w11d5_c3` | `d2_w11d5_c3` | Writing Safe DDL Upgrades and Rollbacks | 8415 |
| 11 | 6 | 1 | `w11d6_c1` | `d2_w11d6_c1` | B-Tree Index Data Structure & Lookup Mechanics | 8316 |
| 11 | 6 | 2 | `w11d6_c2` | `d2_w11d6_c2` | Compound Indexes & The Leftmost Prefix Rule | 8230 |
| 11 | 6 | 3 | `w11d6_c3` | `d2_w11d6_c3` | Index Storage Overhead & Write Performance Impact | 8392 |
| 11 | 7 | 1 | `w11d7_c1` | `d2_w11d7_c1` | Multi-Table Schema Initialization with Constraints | 8749 |
| 11 | 7 | 2 | `w11d7_c2` | `d2_w11d7_c2` | Foreign Key Integrity Enforcement (PRAGMA foreign_keys) | 8987 |
| 11 | 7 | 3 | `w11d7_c3` | `d2_w11d7_c3` | Automated Schema Migration Runner | 8265 |
| 12 | 1 | 1 | `w12d1_c1` | `d2_w12d1_c1` | INNER JOIN for Matching Records Across Tables | 8652 |
| 12 | 1 | 2 | `w12d1_c2` | `d2_w12d1_c2` | LEFT OUTER JOIN for Preserving Unmatched Left Rows | 8812 |
| 12 | 1 | 3 | `w12d1_c3` | `d2_w12d1_c3` | Handling NULL Values Generated by Outer Joins | 8652 |
| 12 | 2 | 1 | `w12d2_c1` | `d2_w12d2_c1` | Aggregate Functions: COUNT, SUM, AVG, MIN, MAX | 8341 |
| 12 | 2 | 2 | `w12d2_c2` | `d2_w12d2_c2` | Grouping Rows with GROUP BY | 7746 |
| 12 | 2 | 3 | `w12d2_c3` | `d2_w12d2_c3` | Filtering Aggregated Groups: WHERE vs HAVING | 8283 |
| 12 | 3 | 1 | `w12d3_c1` | `d2_w12d3_c1` | Scalar Subqueries vs Correlated Subqueries | 8248 |
| 12 | 3 | 2 | `w12d3_c2` | `d2_w12d3_c2` | Common Table Expressions with the WITH Syntax | 8267 |
| 12 | 3 | 3 | `w12d3_c3` | `d2_w12d3_c3` | Readability and Optimization Benefits of CTEs | 8335 |
| 12 | 4 | 1 | `w12d4_c1` | `d2_w12d4_c1` | The OVER Clause & PARTITION BY Syntax | 8390 |
| 12 | 4 | 2 | `w12d4_c2` | `d2_w12d4_c2` | Ranking Functions: ROW_NUMBER(), RANK(), DENSE_RANK() | 8902 |
| 12 | 4 | 3 | `w12d4_c3` | `d2_w12d4_c3` | Running Totals & Moving Averages with Window Frames | 8769 |
| 12 | 5 | 1 | `w12d5_c1` | `d2_w12d5_c1` | The ACID Principles Explained | 8110 |
| 12 | 5 | 2 | `w12d5_c2` | `d2_w12d5_c2` | Transaction Boundaries: BEGIN, COMMIT, and ROLLBACK | 8814 |
| 12 | 5 | 3 | `w12d5_c3` | `d2_w12d5_c3` | Transaction Management in Python sqlite3 | 8462 |
| 12 | 6 | 1 | `w12d6_c1` | `d2_w12d6_c1` | Concurrency Anomalies: Dirty Reads, Non-Repeatable Reads, Phantom Reads | 9095 |
| 12 | 6 | 2 | `w12d6_c2` | `d2_w12d6_c2` | Standard ANSI SQL Isolation Levels | 8309 |
| 12 | 6 | 3 | `w12d6_c3` | `d2_w12d6_c3` | Row-Level Locking vs Optimistic Concurrency Control | 8521 |
| 12 | 7 | 1 | `w12d7_c1` | `d2_w12d7_c1` | Multi-Table Join Aggregation for Financial Reports | 8830 |
| 12 | 7 | 2 | `w12d7_c2` | `d2_w12d7_c2` | Running Balance Calculation with Window Functions | 8391 |
| 12 | 7 | 3 | `w12d7_c3` | `d2_w12d7_c3` | Safe Transactional Balance Transfers | 8090 |
| 13 | 1 | 1 | `w13d1_c1` | `d2_w13d1_c1` | HTTP Request Anatomy: Method, URI, Version, Headers, Body | 8674 |
| 13 | 1 | 2 | `w13d1_c2` | `d2_w13d1_c2` | HTTP Response Anatomy: Status Code, Reason, Headers, Body | 8674 |
| 13 | 1 | 3 | `w13d1_c3` | `d2_w13d1_c3` | Stateless Nature of the HTTP Protocol | 8094 |
| 13 | 2 | 1 | `w13d2_c1` | `d2_w13d2_c1` | Safe HTTP Methods (GET, OPTIONS, HEAD) | 8105 |
| 13 | 2 | 2 | `w13d2_c2` | `d2_w13d2_c2` | Idempotent HTTP Methods (PUT, DELETE) | 8076 |
| 13 | 2 | 3 | `w13d2_c3` | `d2_w13d2_c3` | Partial Resource Modification with PATCH vs PUT | 8294 |
| 13 | 3 | 1 | `w13d3_c1` | `d2_w13d3_c1` | Standard 2xx Success Codes (200 OK, 201 Created, 204 No Content) | 8850 |
| 13 | 3 | 2 | `w13d3_c2` | `d2_w13d3_c2` | Client Error Codes (400, 401, 403, 404, 422) | 8270 |
| 13 | 3 | 3 | `w13d3_c3` | `d2_w13d3_c3` | Server Error Codes (500 Internal, 502 Bad Gateway, 503 Unavailable) | 8937 |
| 13 | 4 | 1 | `w13d4_c1` | `d2_w13d4_c1` | MIME Types & Content-Type: application/json | 8282 |
| 13 | 4 | 2 | `w13d4_c2` | `d2_w13d4_c2` | Authentication with the Authorization: Bearer Header | 8525 |
| 13 | 4 | 3 | `w13d4_c3` | `d2_w13d4_c3` | Cache-Control, ETag, and Conditional Requests | 8336 |
| 13 | 5 | 1 | `w13d5_c1` | `d2_w13d5_c1` | Core REST Architectural Constraints | 8072 |
| 13 | 5 | 2 | `w13d5_c2` | `d2_w13d5_c2` | URI Design: Nouns over Verbs & Plural Collections | 8478 |
| 13 | 5 | 3 | `w13d5_c3` | `d2_w13d5_c3` | Resource Nesting & Sub-Resource Representation | 8391 |
| 13 | 6 | 1 | `w13d6_c1` | `d2_w13d6_c1` | Making GET, POST, PUT, DELETE with httpx | 8159 |
| 13 | 6 | 2 | `w13d6_c2` | `d2_w13d6_c2` | Configuring Strict Connection and Read Timeouts | 8348 |
| 13 | 6 | 3 | `w13d6_c3` | `d2_w13d6_c3` | Handling Network Exceptions & Retry Adapters | 8267 |
| 13 | 7 | 1 | `w13d7_c1` | `d2_w13d7_c1` | Resilient HTTP Client Architecture | 8040 |
| 13 | 7 | 2 | `w13d7_c2` | `d2_w13d7_c2` | Exponential Backoff on 429 Too Many Requests | 8330 |
| 13 | 7 | 3 | `w13d7_c3` | `d2_w13d7_c3` | Response Deserialization & Error Mapping | 8214 |
| 14 | 1 | 1 | `w14d1_c1` | `d2_w14d1_c1` | WSGI vs ASGI Architectural Differences | 8112 |
| 14 | 1 | 2 | `w14d1_c2` | `d2_w14d1_c2` | Uvicorn Event Loop & Request Handling | 8036 |
| 14 | 1 | 3 | `w14d1_c3` | `d2_w14d1_c3` | Creating the FastAPI Application Instance | 8204 |
| 14 | 2 | 1 | `w14d2_c1` | `d2_w14d2_c1` | Route Decorators (@app.get, @app.post) | 8453 |
| 14 | 2 | 2 | `w14d2_c2` | `d2_w14d2_c2` | Path Parameter Extraction & Python Type Hints | 8338 |
| 14 | 2 | 3 | `w14d2_c3` | `d2_w14d2_c3` | Path Parameter Constraints with fastapi.Path | 8250 |
| 14 | 3 | 1 | `w14d3_c1` | `d2_w14d3_c1` | Query Parameter Extraction & Automatic Binding | 8373 |
| 14 | 3 | 2 | `w14d3_c2` | `d2_w14d3_c2` | Optional Parameters with None & Defaults | 8141 |
| 14 | 3 | 3 | `w14d3_c3` | `d2_w14d3_c3` | Query Validation with fastapi.Query (min_length, regex) | 8584 |
| 14 | 4 | 1 | `w14d4_c1` | `d2_w14d4_c1` | Pydantic BaseModel & Data Validation Engine | 8272 |
| 14 | 4 | 2 | `w14d4_c2` | `d2_w14d4_c2` | Field Constraints (gt, lt, pattern, description) | 8412 |
| 14 | 4 | 3 | `w14d4_c3` | `d2_w14d4_c3` | ValidationError Handling & 422 Unprocessable Entity Responses | 8772 |
| 14 | 5 | 1 | `w14d5_c1` | `d2_w14d5_c1` | Ingesting JSON Request Bodies via Pydantic Models | 8412 |
| 14 | 5 | 2 | `w14d5_c2` | `d2_w14d5_c2` | Using response_model to Strip Sensitive Fields (passwords) | 8721 |
| 14 | 5 | 3 | `w14d5_c3` | `d2_w14d5_c3` | Configuring Response Status Codes (status_code=201) | 8518 |
| 14 | 6 | 1 | `w14d6_c1` | `d2_w14d6_c1` | OpenAPI 3.0 Specification Generation | 8113 |
| 14 | 6 | 2 | `w14d6_c2` | `d2_w14d6_c2` | Navigating Swagger UI at /docs | 7939 |
| 14 | 6 | 3 | `w14d6_c3` | `d2_w14d6_c3` | Customizing Endpoint Documentation with docstrings and tags | 8684 |
| 14 | 7 | 1 | `w14d7_c1` | `d2_w14d7_c1` | Complete Create-Read-Update-Delete Route Implementation | 8635 |
| 14 | 7 | 2 | `w14d7_c2` | `d2_w14d7_c2` | Custom HTTP 404 Exception Handling | 8004 |
| 14 | 7 | 3 | `w14d7_c3` | `d2_w14d7_c3` | Automated Validation Testing via OpenAPI | 8144 |
| 15 | 1 | 1 | `w15d1_c1` | `d2_w15d1_c1` | The fastapi.Depends Function & Injection Mechanics | 8504 |
| 15 | 1 | 2 | `w15d1_c2` | `d2_w15d1_c2` | Hierarchical & Nested Dependencies | 8032 |
| 15 | 1 | 3 | `w15d1_c3` | `d2_w15d1_c3` | Yield Dependencies for Automatic Cleanup / Teardown | 8494 |
| 15 | 2 | 1 | `w15d2_c1` | `d2_w15d2_c1` | Subclassing HTTPException with Custom Codes | 8230 |
| 15 | 2 | 2 | `w15d2_c2` | `d2_w15d2_c2` | Registering Global Exception Handlers with @app.exception_handler | 8823 |
| 15 | 2 | 3 | `w15d2_c3` | `d2_w15d2_c3` | Standardizing JSON Error Payloads across the API | 8449 |
| 15 | 3 | 1 | `w15d3_c1` | `d2_w15d3_c1` | Middleware Execution Flow (Before & After Route Handler) | 8655 |
| 15 | 3 | 2 | `w15d3_c2` | `d2_w15d3_c2` | Measuring Request Processing Latency | 8071 |
| 15 | 3 | 3 | `w15d3_c3` | `d2_w15d3_c3` | Injecting Custom Response Headers (X-Process-Time) | 8487 |
| 15 | 4 | 1 | `w15d4_c1` | `d2_w15d4_c1` | Understanding the Same-Origin Policy (SOP) | 8234 |
| 15 | 4 | 2 | `w15d4_c2` | `d2_w15d4_c2` | CORS Preflight Requests (OPTIONS Method) | 8187 |
| 15 | 4 | 3 | `w15d4_c3` | `d2_w15d4_c3` | Configuring CORSMiddleware Origins, Methods & Headers | 8553 |
| 15 | 5 | 1 | `w15d5_c1` | `d2_w15d5_c1` | The BackgroundTasks Class & In-Memory Task Queue | 8352 |
| 15 | 5 | 2 | `w15d5_c2` | `d2_w15d5_c2` | Executing Functions after Response Dispatch | 8216 |
| 15 | 5 | 3 | `w15d5_c3` | `d2_w15d5_c3` | When to Use BackgroundTasks vs Celery Task Queues | 8372 |
| 15 | 6 | 1 | `w15d6_c1` | `d2_w15d6_c1` | Splitting Routes with fastapi.APIRouter | 8123 |
| 15 | 6 | 2 | `w15d6_c2` | `d2_w15d6_c2` | Router Prefixing and Tagging Conventions | 8205 |
| 15 | 6 | 3 | `w15d6_c3` | `d2_w15d6_c3` | Modular Project Directory Layout for Clean Architecture | 8647 |
| 15 | 7 | 1 | `w15d7_c1` | `d2_w15d7_c1` | Multi-Router Composition into Root App | 8121 |
| 15 | 7 | 2 | `w15d7_c2` | `d2_w15d7_c2` | Centralized Configuration Management via pydantic-settings | 8705 |
| 15 | 7 | 3 | `w15d7_c3` | `d2_w15d7_c3` | End-to-End API Integration Testing | 8012 |
| 16 | 1 | 1 | `w16d1_c1` | `d2_w16d1_c1` | SQLAlchemy 2.0 DeclarativeBase Architecture | 8579 |
| 16 | 1 | 2 | `w16d1_c2` | `d2_w16d1_c2` | Mapped[type] and mapped_column() Type Annotations | 8771 |
| 16 | 1 | 3 | `w16d1_c3` | `d2_w16d1_c3` | Primary Keys, Nullability, and Column Constraints | 8771 |
| 16 | 2 | 1 | `w16d2_c1` | `d2_w16d2_c1` | Engine Creation & Dialects (sqlite://, postgresql://) | 8908 |
| 16 | 2 | 2 | `w16d2_c2` | `d2_w16d2_c2` | QueuePool Connection Pooling Mechanics | 8428 |
| 16 | 2 | 3 | `w16d2_c3` | `d2_w16d2_c3` | Session Lifecycle: begin(), commit(), rollback(), close() | 9036 |
| 16 | 3 | 1 | `w16d3_c1` | `d2_w16d3_c1` | Yielding Sessions via get_db Dependency | 8130 |
| 16 | 3 | 2 | `w16d3_c2` | `d2_w16d3_c2` | Automated Session Closing in finally Blocks | 8258 |
| 16 | 3 | 3 | `w16d3_c3` | `d2_w16d3_c3` | Handling Database Exceptions in Route Handlers | 8348 |
| 16 | 4 | 1 | `w16d4_c1` | `d2_w16d4_c1` | Defining relationship() with back_populates | 8208 |
| 16 | 4 | 2 | `w16d4_c2` | `d2_w16d4_c2` | Cascading Operations (cascade='all, delete-orphan') | 8504 |
| 16 | 4 | 3 | `w16d4_c3` | `d2_w16d4_c3` | Eager vs Lazy Loading Strategies (joinedload, selectinload) | 9097 |
| 16 | 5 | 1 | `w16d5_c1` | `d2_w16d5_c1` | Creating Association Tables without Dedicated Classes | 8560 |
| 16 | 5 | 2 | `w16d5_c2` | `d2_w16d5_c2` | Association Object Pattern for Extra Relationship Data | 8589 |
| 16 | 5 | 3 | `w16d5_c3` | `d2_w16d5_c3` | Querying Many-to-Many Relationships in SQLAlchemy 2.0 | 8902 |
| 16 | 6 | 1 | `w16d6_c1` | `d2_w16d6_c1` | Building Queries with select(Model).where() | 8560 |
| 16 | 6 | 2 | `w16d6_c2` | `d2_w16d6_c2` | Extracting Results with session.scalars().all() | 8680 |
| 16 | 6 | 3 | `w16d6_c3` | `d2_w16d6_c3` | Filtering, Ordering, and Pagination with limit() and offset() | 9100 |
| 16 | 7 | 1 | `w16d7_c1` | `d2_w16d7_c1` | Parent-Child Cascade Relationships in Production | 8434 |
| 16 | 7 | 2 | `w16d7_c2` | `d2_w16d7_c2` | Session Injection Across CRUD Services | 8132 |
| 16 | 7 | 3 | `w16d7_c3` | `d2_w16d7_c3` | Preventing the N+1 Query Problem with selectinload | 8402 |
| 17 | 1 | 1 | `w17d1_c1` | `d2_w17d1_c1` | Cryptographic Salts & Rainbow Table Prevention | 8386 |
| 17 | 1 | 2 | `w17d1_c2` | `d2_w17d1_c2` | Adaptive Work Factors & Key Stretching | 8170 |
| 17 | 1 | 3 | `w17d1_c3` | `d2_w17d1_c3` | Password Hashing with passlib (bcrypt and argon2) | 8467 |
| 17 | 2 | 1 | `w17d2_c1` | `d2_w17d2_c1` | JWT Anatomy: Base64Url Encoded Header, Payload, Signature | 8657 |
| 17 | 2 | 2 | `w17d2_c2` | `d2_w17d2_c2` | Standard Claims (sub, exp, iat, iss) | 8090 |
| 17 | 2 | 3 | `w17d2_c3` | `d2_w17d2_c3` | Cryptographic Tamper-Proof Signing Mechanics | 8306 |
| 17 | 3 | 1 | `w17d3_c1` | `d2_w17d3_c1` | OAuth2PasswordBearer Scheme Architecture | 8182 |
| 17 | 3 | 2 | `w17d3_c2` | `d2_w17d3_c2` | Extracting Authorization: Bearer <token> Headers | 8398 |
| 17 | 3 | 3 | `w17d3_c3` | `d2_w17d3_c3` | Automatic Swagger UI Authorize Modal Integration | 8394 |
| 17 | 4 | 1 | `w17d4_c1` | `d2_w17d4_c1` | Token Creation with jwt.encode() and Secret Keys | 8399 |
| 17 | 4 | 2 | `w17d4_c2` | `d2_w17d4_c2` | Token Decoding & Verification with jwt.decode() | 8372 |
| 17 | 4 | 3 | `w17d4_c3` | `d2_w17d4_c3` | Handling ExpiredSignatureError & InvalidTokenError | 8442 |
| 17 | 5 | 1 | `w17d5_c1` | `d2_w17d5_c1` | Building the get_current_user Dependency | 8185 |
| 17 | 5 | 2 | `w17d5_c2` | `d2_w17d5_c2` | Database User Verification & Active Status Checks | 8431 |
| 17 | 5 | 3 | `w17d5_c3` | `d2_w17d5_c3` | Protecting Private Routes with Dependency Injection | 8427 |
| 17 | 6 | 1 | `w17d6_c1` | `d2_w17d6_c1` | Role-Based Permission Modeling | 7907 |
| 17 | 6 | 2 | `w17d6_c2` | `d2_w17d6_c2` | Building Role-Checking Dependency Factories | 8284 |
| 17 | 6 | 3 | `w17d6_c3` | `d2_w17d6_c3` | Returning HTTP 403 Forbidden for Unauthorized Roles | 8477 |
| 17 | 7 | 1 | `w17d7_c1` | `d2_w17d7_c1` | User Registration with Password Hashing | 8173 |
| 17 | 7 | 2 | `w17d7_c2` | `d2_w17d7_c2` | OAuth2 Token Endpoint Issuing JWTs | 8024 |
| 17 | 7 | 3 | `w17d7_c3` | `d2_w17d7_c3` | Role-Protected Admin Management Endpoints | 8213 |
| 18 | 1 | 1 | `w18d1_c1` | `d2_w18d1_c1` | The Role of Alembic in SQLAlchemy Projects | 8517 |
| 18 | 1 | 2 | `w18d1_c2` | `d2_w18d1_c2` | Alembic Directory Layout: env.py, script.py.mako, versions/ | 8665 |
| 18 | 1 | 3 | `w18d1_c3` | `d2_w18d1_c3` | Configuring sqlalchemy.url and target_metadata | 8637 |
| 18 | 2 | 1 | `w18d2_c1` | `d2_w18d2_c1` | Generating Revisions with alembic revision --autogenerate | 8611 |
| 18 | 2 | 2 | `w18d2_c2` | `d2_w18d2_c2` | Inspecting upgrade() and downgrade() Functions | 8315 |
| 18 | 2 | 3 | `w18d2_c3` | `d2_w18d2_c3` | Limitations of Autogenerate (constraints, table renames) | 8584 |
| 18 | 3 | 1 | `w18d3_c1` | `d2_w18d3_c1` | Applying Migrations with alembic upgrade head | 8284 |
| 18 | 3 | 2 | `w18d3_c2` | `d2_w18d3_c2` | Stepwise Rollbacks with alembic downgrade -1 | 8257 |
| 18 | 3 | 3 | `w18d3_c3` | `d2_w18d3_c3` | Inspecting the alembic_version Table in SQLite/PostgreSQL | 8964 |
| 18 | 4 | 1 | `w18d4_c1` | `d2_w18d4_c1` | Running EXPLAIN QUERY PLAN in SQL | 8277 |
| 18 | 4 | 2 | `w18d4_c2` | `d2_w18d4_c2` | Identifying Full Table Scans (SCAN TABLE) vs Index Searches | 9005 |
| 18 | 4 | 3 | `w18d4_c3` | `d2_w18d4_c3` | Measuring Query Execution Times | 8213 |
| 18 | 5 | 1 | `w18d5_c1` | `d2_w18d5_c1` | Column Cardinality & Index Selectivity | 8360 |
| 18 | 5 | 2 | `w18d5_c2` | `d2_w18d5_c2` | Composite Indexes for Multi-Column WHERE Clauses | 8660 |
| 18 | 5 | 3 | `w18d5_c3` | `d2_w18d5_c3` | Covering Indexes for Zero-Heap-Access Queries | 8570 |
| 18 | 6 | 1 | `w18d6_c1` | `d2_w18d6_c1` | QueuePool Configuration (pool_size, max_overflow, pool_timeout) | 8828 |
| 18 | 6 | 2 | `w18d6_c2` | `d2_w18d6_c2` | Handling Database Dropped Connections (pool_recycle) | 8849 |
| 18 | 6 | 3 | `w18d6_c3` | `d2_w18d6_c3` | Detecting Unclosed Session Leaks | 7929 |
| 18 | 7 | 1 | `w18d7_c1` | `d2_w18d7_c1` | Multi-Version Alembic Migration Pipeline | 8194 |
| 18 | 7 | 2 | `w18d7_c2` | `d2_w18d7_c2` | Benchmarking Query Speed Before and After Indexing | 8464 |
| 18 | 7 | 3 | `w18d7_c3` | `d2_w18d7_c3` | Connection Pool Stress Testing | 7925 |
| 19 | 1 | 1 | `w19d1_c1` | `d2_w19d1_c1` | Synchronous Blocking vs Asynchronous Non-Blocking I/O | 8668 |
| 19 | 1 | 2 | `w19d1_c2` | `d2_w19d1_c2` | The Event Loop Scheduling Cycle | 8074 |
| 19 | 1 | 3 | `w19d1_c3` | `d2_w19d1_c3` | Cooperative Multitasking & Yielding Execution | 8452 |
| 19 | 2 | 1 | `w19d2_c1` | `d2_w19d2_c1` | The async def Coroutine Function Syntax | 8274 |
| 19 | 2 | 2 | `w19d2_c2` | `d2_w19d2_c2` | The await Expression & Awaitable Objects | 8302 |
| 19 | 2 | 3 | `w19d2_c3` | `d2_w19d2_c3` | Why Calling a Coroutine Directly Does Not Execute It | 8625 |
| 19 | 3 | 1 | `w19d3_c1` | `d2_w19d3_c1` | Creating Tasks with asyncio.create_task() | 8307 |
| 19 | 3 | 2 | `w19d3_c2` | `d2_w19d3_c2` | Concurrent Task Execution on the Event Loop | 8362 |
| 19 | 3 | 3 | `w19d3_c3` | `d2_w19d3_c3` | Inspecting Task Status (done, cancelled, exception) | 8577 |
| 19 | 4 | 1 | `w19d4_c1` | `d2_w19d4_c1` | Aggregating Results with asyncio.gather() | 8358 |
| 19 | 4 | 2 | `w19d4_c2` | `d2_w19d4_c2` | Exception Handling in Concurrent Tasks (return_exceptions=True) | 8952 |
| 19 | 4 | 3 | `w19d4_c3` | `d2_w19d4_c3` | Modern Structured Concurrency with asyncio.TaskGroup | 8655 |
| 19 | 5 | 1 | `w19d5_c1` | `d2_w19d5_c1` | Enforcing Timeouts with asyncio.wait_for() and asyncio.timeout() | 8955 |
| 19 | 5 | 2 | `w19d5_c2` | `d2_w19d5_c2` | Task Cancellation Mechanics & asyncio.CancelledError | 8631 |
| 19 | 5 | 3 | `w19d5_c3` | `d2_w19d5_c3` | Protecting Invariants with asyncio.shield() | 8388 |
| 19 | 6 | 1 | `w19d6_c1` | `d2_w19d6_c1` | The asyncio.Queue Class & Buffer Bounds | 8278 |
| 19 | 6 | 2 | `w19d6_c2` | `d2_w19d6_c2` | Producer-Consumer Pipeline Implementation | 8331 |
| 19 | 6 | 3 | `w19d6_c3` | `d2_w19d6_c3` | Signaling Completion with queue.join() and task_done() | 8681 |
| 19 | 7 | 1 | `w19d7_c1` | `d2_w19d7_c1` | Bounded Concurrency with asyncio.Semaphore | 8388 |
| 19 | 7 | 2 | `w19d7_c2` | `d2_w19d7_c2` | Streaming Non-Blocking HTTP Requests with httpx.AsyncClient | 8858 |
| 19 | 7 | 3 | `w19d7_c3` | `d2_w19d7_c3` | Clean Task Cancellation and Graceful Shutdown | 8469 |
| 20 | 1 | 1 | `w20d1_c1` | `d2_w20d1_c1` | The CPython Global Interpreter Lock Architecture | 8436 |
| 20 | 1 | 2 | `w20d1_c2` | `d2_w20d1_c2` | Why Multi-Threading Accelerates I/O but Not CPU Tasks | 8566 |
| 20 | 1 | 3 | `w20d1_c3` | `d2_w20d1_c3` | Recent Developments: Free-Threaded Python (PEP 703) | 8517 |
| 20 | 2 | 1 | `w20d2_c1` | `d2_w20d2_c1` | Creating Threads with threading.Thread | 8054 |
| 20 | 2 | 2 | `w20d2_c2` | `d2_w20d2_c2` | Thread Lifecycle: start(), join(), and is_alive() | 8677 |
| 20 | 2 | 3 | `w20d2_c3` | `d2_w20d2_c3` | Daemon Threads vs Non-Daemon Threads | 8000 |
| 20 | 3 | 1 | `w20d3_c1` | `d2_w20d3_c1` | Anatomy of a Multithreaded Race Condition | 8207 |
| 20 | 3 | 2 | `w20d3_c2` | `d2_w20d3_c2` | Mutual Exclusion Locks (threading.Lock & with lock:) | 8444 |
| 20 | 3 | 3 | `w20d3_c3` | `d2_w20d3_c3` | Deadlocks & Lock Ordering Strategies | 8062 |
| 20 | 4 | 1 | `w20d4_c1` | `d2_w20d4_c1` | The multiprocessing.Process Class Architecture | 8339 |
| 20 | 4 | 2 | `w20d4_c2` | `d2_w20d4_c2` | Independent Memory Spaces Across OS Processes | 8324 |
| 20 | 4 | 3 | `w20d4_c3` | `d2_w20d4_c3` | Spawning Methods: fork vs spawn across OS platforms | 8488 |
| 20 | 5 | 1 | `w20d5_c1` | `d2_w20d5_c1` | Inter-Process Communication with multiprocessing.Queue | 8508 |
| 20 | 5 | 2 | `w20d5_c2` | `d2_w20d5_c2` | Data Serialization & IPC Pickling Overhead | 8246 |
| 20 | 5 | 3 | `w20d5_c3` | `d2_w20d5_c3` | Process Synchronization with multiprocessing.Event | 8400 |
| 20 | 6 | 1 | `w20d6_c1` | `d2_w20d6_c1` | ThreadPoolExecutor for High-Concurrency I/O | 8322 |
| 20 | 6 | 2 | `w20d6_c2` | `d2_w20d6_c2` | ProcessPoolExecutor for Parallel Number Crunching | 8496 |
| 20 | 6 | 3 | `w20d6_c3` | `d2_w20d6_c3` | Mapping Tasks with executor.map() and as_completed() | 8496 |
| 20 | 7 | 1 | `w20d7_c1` | `d2_w20d7_c1` | Hybrid Concurrency Architecture (Threads + Processes) | 8609 |
| 20 | 7 | 2 | `w20d7_c2` | `d2_w20d7_c2` | Benchmarking CPU Utilization Across Cores | 8265 |
| 20 | 7 | 3 | `w20d7_c3` | `d2_w20d7_c3` | Graceful Executor Teardown on Interruption | 8294 |
| 21 | 1 | 1 | `w21d1_c1` | `d2_w21d1_c1` | Pytest Test Discovery Rules (test_*.py and *_test.py) | 8562 |
| 21 | 1 | 2 | `w21d1_c2` | `d2_w21d1_c2` | Writing Clean Assertions with Plain assert | 8181 |
| 21 | 1 | 3 | `w21d1_c3` | `d2_w21d1_c3` | Running Tests with CLI Flags (-v, -s, -k, -m) | 8262 |
| 21 | 2 | 1 | `w21d2_c1` | `d2_w21d2_c1` | Defining Fixtures with @pytest.fixture | 8070 |
| 21 | 2 | 2 | `w21d2_c2` | `d2_w21d2_c2` | Setup and Teardown Logic via the yield Statement | 8384 |
| 21 | 2 | 3 | `w21d2_c3` | `d2_w21d2_c3` | Fixture Scoping: function, class, module, session | 8443 |
| 21 | 3 | 1 | `w21d3_c1` | `d2_w21d3_c1` | The @pytest.mark.parametrize Decorator | 8451 |
| 21 | 3 | 2 | `w21d3_c2` | `d2_w21d3_c2` | Defining Clean Test Matrices and IDs | 8025 |
| 21 | 3 | 3 | `w21d3_c3` | `d2_w21d3_c3` | Testing Edge Cases and Boundary Conditions Efficiently | 8511 |
| 21 | 4 | 1 | `w21d4_c1` | `d2_w21d4_c1` | FastAPI TestClient Setup & In-Memory Request Dispatch | 8504 |
| 21 | 4 | 2 | `w21d4_c2` | `d2_w21d4_c2` | Asserting HTTP Status Codes and JSON Response Payloads | 8524 |
| 21 | 4 | 3 | `w21d4_c3` | `d2_w21d4_c3` | Overriding Dependencies with app.dependency_overrides | 8512 |
| 21 | 5 | 1 | `w21d5_c1` | `d2_w21d5_c1` | The MagicMock Object & Method Call Assertions | 8248 |
| 21 | 5 | 2 | `w21d5_c2` | `d2_w21d5_c2` | Patching Objects and Functions with unittest.mock.patch | 8518 |
| 21 | 5 | 3 | `w21d5_c3` | `d2_w21d5_c3` | Safe Environment Variable Overrides with pytest.monkeypatch | 8640 |
| 21 | 6 | 1 | `w21d6_c1` | `d2_w21d6_c1` | Ephemeral In-Memory Database Fixtures (sqlite:///:memory:) | 9017 |
| 21 | 6 | 2 | `w21d6_c2` | `d2_w21d6_c2` | Applying SQLAlchemy DDL at Test Setup | 8387 |
| 21 | 6 | 3 | `w21d6_c3` | `d2_w21d6_c3` | Transactional Rollback per Test Method for Isolation | 8837 |
| 21 | 7 | 1 | `w21d7_c1` | `d2_w21d7_c1` | Measuring Code Coverage with pytest --cov | 8199 |
| 21 | 7 | 2 | `w21d7_c2` | `d2_w21d7_c2` | Identifying Untested Edge Cases and Error Handlers | 8520 |
| 21 | 7 | 3 | `w21d7_c3` | `d2_w21d7_c3` | Enforcing Coverage Gates in CI Pipelines | 8239 |
| 22 | 1 | 1 | `w22d1_c1` | `d2_w22d1_c1` | The CPython PyMalloc Allocator Architecture | 8296 |
| 22 | 1 | 2 | `w22d1_c2` | `d2_w22d1_c2` | Arenas (256KB), Pools (4KB), and Blocks (size classes) | 8615 |
| 22 | 1 | 3 | `w22d1_c3` | `d2_w22d1_c3` | When CPython Delegates to System malloc() | 8238 |
| 22 | 2 | 1 | `w22d2_c1` | `d2_w22d2_c1` | How PyObject.ob_refcnt Tracks References | 8211 |
| 22 | 2 | 2 | `w22d2_c2` | `d2_w22d2_c2` | Incrementing & Decrementing Reference Counts in CPython | 8616 |
| 22 | 2 | 3 | `w22d2_c3` | `d2_w22d2_c3` | Inspecting References with sys.getrefcount() | 8319 |
| 22 | 3 | 1 | `w22d3_c1` | `d2_w22d3_c1` | The Cyclic Reference Problem (Self-Referential Objects) | 8640 |
| 22 | 3 | 2 | `w22d3_c2` | `d2_w22d3_c2` | Generational Garbage Collection (Gen 0, Gen 1, Gen 2) | 8586 |
| 22 | 3 | 3 | `w22d3_c3` | `d2_w22d3_c3` | Inspecting and Controlling the gc Module (gc.collect()) | 8640 |
| 22 | 4 | 1 | `w22d4_c1` | `d2_w22d4_c1` | Deterministic Profiling with cProfile.run() | 8208 |
| 22 | 4 | 2 | `w22d4_c2` | `d2_w22d4_c2` | Interpreting pstats Output: ncalls, tottime, cumtime | 8451 |
| 22 | 4 | 3 | `w22d4_c3` | `d2_w22d4_c3` | Visualizing Call Trees with SnakeViz | 8019 |
| 22 | 5 | 1 | `w22d5_c1` | `d2_w22d5_c1` | Starting Memory Tracing with tracemalloc.start() | 8367 |
| 22 | 5 | 2 | `w22d5_c2` | `d2_w22d5_c2` | Taking and Comparing Memory Snapshots | 8070 |
| 22 | 5 | 3 | `w22d5_c3` | `d2_w22d5_c3` | Pinpointing Top Memory-Consuming Code Lines | 8232 |
| 22 | 6 | 1 | `w22d6_c1` | `d2_w22d6_c1` | Disassembling Functions with dis.dis() | 8094 |
| 22 | 6 | 2 | `w22d6_c2` | `d2_w22d6_c2` | Understanding Bytecode Opcodes (LOAD_FAST, BINARY_OP) | 8499 |
| 22 | 6 | 3 | `w22d6_c3` | `d2_w22d6_c3` | Bytecode Efficiency: Local Variables vs Global Lookups | 8531 |
| 22 | 7 | 1 | `w22d7_c1` | `d2_w22d7_c1` | Capturing Baseline Memory Profiles | 8062 |
| 22 | 7 | 2 | `w22d7_c2` | `d2_w22d7_c2` | Isolating Circular References and Clearing Caches | 8497 |
| 22 | 7 | 3 | `w22d7_c3` | `d2_w22d7_c3` | Verifying Post-Optimization Latency and Memory Footprint | 8700 |
| 23 | 1 | 1 | `w23d1_c1` | `d2_w23d1_c1` | Redis In-Memory Architecture & Sub-Millisecond Latency | 8593 |
| 23 | 1 | 2 | `w23d1_c2` | `d2_w23d1_c2` | Core Data Structures: Strings, Hashes, Lists, Sets | 8449 |
| 23 | 1 | 3 | `w23d1_c3` | `d2_w23d1_c3` | Connecting to Redis from Python with redis-py | 8264 |
| 23 | 2 | 1 | `w23d2_c1` | `d2_w23d2_c1` | The Cache-Aside (Lazy-Loading) Flowchart | 8124 |
| 23 | 2 | 2 | `w23d2_c2` | `d2_w23d2_c2` | Setting Keys with Expiration Time (SETEX / EX) | 8294 |
| 23 | 2 | 3 | `w23d2_c3` | `d2_w23d2_c3` | Handling Cache Misses and Re-Populating Redis | 8259 |
| 23 | 3 | 1 | `w23d3_c1` | `d2_w23d3_c1` | Cache Invalidation on Write (Cache-Through vs Invalidation) | 8694 |
| 23 | 3 | 2 | `w23d3_c2` | `d2_w23d3_c2` | The Thundering Herd / Cache Stampede Problem | 8289 |
| 23 | 3 | 3 | `w23d3_c3` | `d2_w23d3_c3` | Mitigation Strategies: Distributed Locks and Probabilistic Early Expiration | 9135 |
| 23 | 4 | 1 | `w23d4_c1` | `d2_w23d4_c1` | Why Long-Running Work Cannot Block HTTP Request Loops | 8671 |
| 23 | 4 | 2 | `w23d4_c2` | `d2_w23d4_c2` | Celery Architecture: Client, Broker, Worker, Result Backend | 8832 |
| 23 | 4 | 3 | `w23d4_c3` | `d2_w23d4_c3` | Configuring the Celery Application Instance | 8401 |
| 23 | 5 | 1 | `w23d5_c1` | `d2_w23d5_c1` | The @celery.task Decorator Syntax | 8352 |
| 23 | 5 | 2 | `w23d5_c2` | `d2_w23d5_c2` | Dispatching Tasks with task.delay() and apply_async() | 8700 |
| 23 | 5 | 3 | `w23d5_c3` | `d2_w23d5_c3` | Task Parameter Serialization Constraints (JSON) | 8538 |
| 23 | 6 | 1 | `w23d6_c1` | `d2_w23d6_c1` | Configuring max_retries and default_retry_delay | 8406 |
| 23 | 6 | 2 | `w23d6_c2` | `d2_w23d6_c2` | Exponential Backoff on Transient External Failures | 8493 |
| 23 | 6 | 3 | `w23d6_c3` | `d2_w23d6_c3` | Dead Letter Queues for Unrecoverable Task Failures | 8493 |
| 23 | 7 | 1 | `w23d7_c1` | `d2_w23d7_c1` | Non-Blocking HTTP Endpoint Dispatching Celery Jobs | 8513 |
| 23 | 7 | 2 | `w23d7_c2` | `d2_w23d7_c2` | Polling Job Completion Status in Redis | 8154 |
| 23 | 7 | 3 | `w23d7_c3` | `d2_w23d7_c3` | Automated Worker Scalability and Fault Recovery | 8420 |
| 24 | 1 | 1 | `w24d1_c1` | `d2_w24d1_c1` | Virtual Machines vs Lightweight Docker Containers | 8476 |
| 24 | 1 | 2 | `w24d1_c2` | `d2_w24d1_c2` | Anatomy of a Docker Image Layer Architecture | 8341 |
| 24 | 1 | 3 | `w24d1_c3` | `d2_w24d1_c3` | Core Instructions: FROM, WORKDIR, COPY, RUN, CMD | 8455 |
| 24 | 2 | 1 | `w24d2_c1` | `d2_w24d2_c1` | Optimizing Layer Caching: Copying requirements.txt First | 8671 |
| 24 | 2 | 2 | `w24d2_c2` | `d2_w24d2_c2` | Virtual Environments vs System Installs in Containers | 8584 |
| 24 | 2 | 3 | `w24d2_c3` | `d2_w24d2_c3` | Handling Non-Root Users for Security (USER appuser) | 8530 |
| 24 | 3 | 1 | `w24d3_c1` | `d2_w24d3_c1` | The Multi-Stage Dockerfile Pattern (builder vs runner) | 8587 |
| 24 | 3 | 2 | `w24d3_c2` | `d2_w24d3_c2` | Eliminating Compilers and Header Files from Final Images | 8641 |
| 24 | 3 | 3 | `w24d3_c3` | `d2_w24d3_c3` | Shrinking Images from 1GB to <100MB with distroless/alpine | 8695 |
| 24 | 4 | 1 | `w24d4_c1` | `d2_w24d4_c1` | The 12-Factor App Configuration Principles | 8273 |
| 24 | 4 | 2 | `w24d4_c2` | `d2_w24d4_c2` | Passing Environment Variables with -e and --env-file | 8481 |
| 24 | 4 | 3 | `w24d4_c3` | `d2_w24d4_c3` | Never Storing Credentials in Docker Image Layers | 8431 |
| 24 | 5 | 1 | `w24d5_c1` | `d2_w24d5_c1` | Docker Bridge Networks & Inter-Container DNS | 8308 |
| 24 | 5 | 2 | `w24d5_c2` | `d2_w24d5_c2` | Writing docker-compose.yml Services and Ports | 8335 |
| 24 | 5 | 3 | `w24d5_c3` | `d2_w24d5_c3` | Service Dependencies & Healthchecks (depends_on) | 8416 |
| 24 | 6 | 1 | `w24d6_c1` | `d2_w24d6_c1` | Container Ephemeral Filesystem vs Persistent Storage | 8506 |
| 24 | 6 | 2 | `w24d6_c2` | `d2_w24d6_c2` | Docker Named Volumes (volumes:) Configuration | 8317 |
| 24 | 6 | 3 | `w24d6_c3` | `d2_w24d6_c3` | Database Data Directory Mounting (/var/lib/postgresql/data) | 9047 |
| 24 | 7 | 1 | `w24d7_c1` | `d2_w24d7_c1` | Multi-Stage Production Dockerfile Implementation | 8437 |
| 24 | 7 | 2 | `w24d7_c2` | `d2_w24d7_c2` | Full-Stack Orchestration via docker-compose up | 8383 |
| 24 | 7 | 3 | `w24d7_c3` | `d2_w24d7_c3` | Automated Healthcheck and Container Teardown | 8329 |
| 25 | 1 | 1 | `w25d1_c1` | `d2_w25d1_c1` | Monolithic Architecture Strengths and Bottlenecks | 8452 |
| 25 | 1 | 2 | `w25d1_c2` | `d2_w25d1_c2` | Decomposing Systems into Microservices by Domain | 8423 |
| 25 | 1 | 3 | `w25d1_c3` | `d2_w25d1_c3` | Inter-Service Communication: Synchronous REST vs Async Events | 8897 |
| 25 | 2 | 1 | `w25d2_c1` | `d2_w25d2_c1` | The Reverse Proxy Pattern Architecture | 8058 |
| 25 | 2 | 2 | `w25d2_c2` | `d2_w25d2_c2` | Load Balancing Algorithms: Round-Robin, Least Connections, IP Hash | 8869 |
| 25 | 2 | 3 | `w25d2_c3` | `d2_w25d2_c3` | Terminating TLS/SSL at the Reverse Proxy | 8112 |
| 25 | 3 | 1 | `w25d3_c1` | `d2_w25d3_c1` | The Token Bucket & Leaky Bucket Rate Limiting Algorithms | 8588 |
| 25 | 3 | 2 | `w25d3_c2` | `d2_w25d3_c2` | Implementing Redis-Backed Rate Limiting in Python | 8399 |
| 25 | 3 | 3 | `w25d3_c3` | `d2_w25d3_c3` | Returning HTTP 429 Too Many Requests with Retry-After | 8507 |
| 25 | 4 | 1 | `w25d4_c1` | `d2_w25d4_c1` | Structured Logging with structlog or Python logging | 8463 |
| 25 | 4 | 2 | `w25d4_c2` | `d2_w25d4_c2` | Injecting Correlation IDs (X-Request-ID) Across Services | 8699 |
| 25 | 4 | 3 | `w25d4_c3` | `d2_w25d4_c3` | Distributed Tracing Concepts with OpenTelemetry | 8355 |
| 25 | 5 | 1 | `w25d5_c1` | `d2_w25d5_c1` | Liveness vs Readiness Probes in Cloud Orchestrators | 8540 |
| 25 | 5 | 2 | `w25d5_c2` | `d2_w25d5_c2` | Checking Downstream Database Connectivity in Health Checks | 9101 |
| 25 | 5 | 3 | `w25d5_c3` | `d2_w25d5_c3` | Handling SIGTERM and SIGINT for Graceful Worker Shutdown | 8690 |
| 25 | 6 | 1 | `w25d6_c1` | `d2_w25d6_c1` | Calculating Total Max Connections Across Scale Sets | 8874 |
| 25 | 6 | 2 | `w25d6_c2` | `d2_w25d6_c2` | Using PgBouncer for External Connection Pooling | 8746 |
| 25 | 6 | 3 | `w25d6_c3` | `d2_w25d6_c3` | Setting Reasonable Idle and Max Connection Limits | 8810 |
| 25 | 7 | 1 | `w25d7_c1` | `d2_w25d7_c1` | Nginx Upstream Configuration & Load Balancing | 8365 |
| 25 | 7 | 2 | `w25d7_c2` | `d2_w25d7_c2` | Simulating Node Failure & Automatic Failover | 8336 |
| 25 | 7 | 3 | `w25d7_c3` | `d2_w25d7_c3` | End-to-End Stress Testing under Concurrent Traffic | 8510 |
| 26 | 1 | 1 | `w26d1_c1` | `d2_w26d1_c1` | GitHub Actions Workflow Syntax (.github/workflows/ci.yml) | 8583 |
| 26 | 1 | 2 | `w26d1_c2` | `d2_w26d1_c2` | Configuring Python Matrix Builds (3.11, 3.12, 3.13) | 8421 |
| 26 | 1 | 3 | `w26d1_c3` | `d2_w26d1_c3` | Caching Pip Dependencies for Sub-Minute CI Runs | 8313 |
| 26 | 2 | 1 | `w26d2_c1` | `d2_w26d2_c1` | Lightning-Fast Linting and Formatting with Ruff | 8340 |
| 26 | 2 | 2 | `w26d2_c2` | `d2_w26d2_c2` | Strict Static Type Checking with Mypy | 8070 |
| 26 | 2 | 3 | `w26d2_c3` | `d2_w26d2_c3` | Pre-Commit Hooks for Developer Velocity | 8180 |
| 26 | 3 | 1 | `w26d3_c1` | `d2_w26d3_c1` | Automated Docker Build & Push in CI Pipelines | 8356 |
| 26 | 3 | 2 | `w26d3_c2` | `d2_w26d3_c2` | Semantic Version Tagging (v1.0.0, latest, sha) | 8383 |
| 26 | 3 | 3 | `w26d3_c3` | `d2_w26d3_c3` | Container Image Vulnerability Scanning (Trivy) | 8383 |
| 26 | 4 | 1 | `w26d4_c1` | `d2_w26d4_c1` | Rolling Updates vs Blue-Green vs Canary Deployments | 8540 |
| 26 | 4 | 2 | `w26d4_c2` | `d2_w26d4_c2` | Traffic Shifting at the Load Balancer | 8134 |
| 26 | 4 | 3 | `w26d4_c3` | `d2_w26d4_c3` | Handling In-Flight Requests During Pod Eviction | 8426 |
| 26 | 5 | 1 | `w26d5_c1` | `d2_w26d5_c1` | The Expand-Contract Migration Pattern | 8403 |
| 26 | 5 | 2 | `w26d5_c2` | `d2_w26d5_c2` | Adding Nullable Columns and Backward-Compatible Changes | 8943 |
| 26 | 5 | 3 | `w26d5_c3` | `d2_w26d5_c3` | Decommissioning Legacy Columns Safely | 8403 |
| 26 | 6 | 1 | `w26d6_c1` | `d2_w26d6_c1` | Exposing Prometheus Metrics in FastAPI (prometheus-fastapi-instrumentator) | 9119 |
| 26 | 6 | 2 | `w26d6_c2` | `d2_w26d6_c2` | Counter, Gauge, and Histogram Metric Types | 8211 |
| 26 | 6 | 3 | `w26d6_c3` | `d2_w26d6_c3` | Alerting Rules for High 5xx Rates and Latency Spikes | 8481 |
| 26 | 7 | 1 | `w26d7_c1` | `d2_w26d7_c1` | End-to-End Automated CI/CD Pipeline Verification | 8462 |
| 26 | 7 | 2 | `w26d7_c2` | `d2_w26d7_c2` | Full Stack Health Verification under Simulated User Load | 8685 |
| 26 | 7 | 3 | `w26d7_c3` | `d2_w26d7_c3` | 26-Week Journey Retrospective & Final Mastery Assessment | 8685 |

## Appendix B. Archived ID lists by group (257)

- Domain 1, week 1, prefix `d1_w...` (6): d1_w1d6_c1, d1_w1d6_c2, d1_w1d6_c3, d1_w1d7_c1, d1_w1d7_c2, d1_w1d7_c3
- Domain 1, week 2, prefix `d1_w...` (21): d1_w2d1_c1, d1_w2d1_c2, d1_w2d1_c3, d1_w2d2_c1, d1_w2d2_c2, d1_w2d2_c3, d1_w2d3_c1, d1_w2d3_c2, d1_w2d3_c3, d1_w2d4_c1, d1_w2d4_c2, d1_w2d4_c3, d1_w2d5_c1, d1_w2d5_c2, d1_w2d5_c3, d1_w2d6_c1, d1_w2d6_c2, d1_w2d6_c3, d1_w2d7_c1, d1_w2d7_c2, d1_w2d7_c3
- Domain 2, week 1, prefix `d2_w...` (21): d2_w1d1_c1, d2_w1d1_c2, d2_w1d1_c3, d2_w1d2_c1, d2_w1d2_c2, d2_w1d2_c3, d2_w1d3_c1, d2_w1d3_c2, d2_w1d3_c3, d2_w1d4_c1, d2_w1d4_c2, d2_w1d4_c3, d2_w1d5_c1, d2_w1d5_c2, d2_w1d5_c3, d2_w1d6_c1, d2_w1d6_c2, d2_w1d6_c3, d2_w1d7_c1, d2_w1d7_c2, d2_w1d7_c3
- Domain 2, week 1, prefix `py_w...` (4): py_w1d4_loops_iteration, py_w1d5_functions_scope, py_w1d6_cli_architecture, py_w1d7_weekly_recap
- Domain 2, week 1, prefix `w1d1...` (3): w1d1_c1, w1d1_c2, w1d1_c3
- Domain 2, week 1, prefix `w1d2...` (3): w1d2_c1, w1d2_c2, w1d2_c3
- Domain 2, week 1, prefix `w1d3...` (3): w1d3_c1, w1d3_c2, w1d3_c3
- Domain 2, week 1, prefix `w1d4...` (3): w1d4_c1, w1d4_c2, w1d4_c3
- Domain 2, week 1, prefix `w1d5...` (3): w1d5_c1, w1d5_c2, w1d5_c3
- Domain 2, week 1, prefix `w1d6...` (3): w1d6_c1, w1d6_c2, w1d6_c3
- Domain 2, week 1, prefix `w1d7...` (3): w1d7_c1, w1d7_c2, w1d7_c3
- Domain 2, week 2, prefix `d2_w...` (21): d2_w2d1_c1, d2_w2d1_c2, d2_w2d1_c3, d2_w2d2_c1, d2_w2d2_c2, d2_w2d2_c3, d2_w2d3_c1, d2_w2d3_c2, d2_w2d3_c3, d2_w2d4_c1, d2_w2d4_c2, d2_w2d4_c3, d2_w2d5_c1, d2_w2d5_c2, d2_w2d5_c3, d2_w2d6_c1, d2_w2d6_c2, d2_w2d6_c3, d2_w2d7_c1, d2_w2d7_c2, d2_w2d7_c3
- Domain 2, week 2, prefix `py_w...` (12): py_w2d1_dict_basics, py_w2d1_dict_iteration, py_w2d2_sets_uniqueness, py_w2d2_set_operations, py_w2d3_tuples_immutability, py_w2d3_extended_unpacking, py_w2d4_function_arguments, py_w2d4_args_kwargs, py_w2d5_scope_legb, py_w2d5_lambda_closures, py_w2d6_data_pipeline, py_w2d7_weekly_recap
- Domain 2, week 2, prefix `w2d1...` (3): w2d1_c1, w2d1_c2, w2d1_c3
- Domain 2, week 2, prefix `w2d2...` (3): w2d2_c1, w2d2_c2, w2d2_c3
- Domain 2, week 2, prefix `w2d3...` (3): w2d3_c1, w2d3_c2, w2d3_c3
- Domain 2, week 2, prefix `w2d4...` (3): w2d4_c1, w2d4_c2, w2d4_c3
- Domain 2, week 2, prefix `w2d5...` (3): w2d5_c1, w2d5_c2, w2d5_c3
- Domain 2, week 2, prefix `w2d6...` (3): w2d6_c1, w2d6_c2, w2d6_c3
- Domain 2, week 2, prefix `w2d7...` (3): w2d7_c1, w2d7_c2, w2d7_c3
- Domain 3, week 1, prefix `d3_w...` (14): d3_w1d4_c1, d3_w1d4_c2, d3_w1d4_c3, d3_w1d5_c1, d3_w1d5_c2, d3_w1d5_c3, d3_w1d6_c1, d3_w1d6_c2, d3_w1d6_c3, d3_w1d7_c1, d3_w1d7_c2, d3_w1d7_c3, d3_w1d4_c4, d3_w1d5_c4
- Domain 3, week 2, prefix `d3_w...` (26): d3_w2d1_c1, d3_w2d1_c2, d3_w2d1_c3, d3_w2d2_c1, d3_w2d2_c2, d3_w2d2_c3, d3_w2d3_c1, d3_w2d3_c2, d3_w2d3_c3, d3_w2d4_c1, d3_w2d4_c2, d3_w2d4_c3, d3_w2d5_c1, d3_w2d5_c2, d3_w2d5_c3, d3_w2d6_c1, d3_w2d6_c2, d3_w2d6_c3, d3_w2d7_c1, d3_w2d7_c2, d3_w2d7_c3, d3_w2d1_c4, d3_w2d2_c4, d3_w2d3_c4, d3_w2d4_c4, d3_w2d5_c4
- Domain 4, week 1, prefix `d4_w...` (22): d4_w1d2_c1, d4_w1d2_c2, d4_w1d2_c3, d4_w1d2_c4, d4_w1d3_c1, d4_w1d3_c2, d4_w1d3_c3, d4_w1d3_c4, d4_w1d4_c1, d4_w1d4_c2, d4_w1d4_c3, d4_w1d4_c4, d4_w1d5_c1, d4_w1d5_c2, d4_w1d5_c3, d4_w1d5_c4, d4_w1d6_c1, d4_w1d6_c2, d4_w1d6_c3, d4_w1d7_c1, d4_w1d7_c2, d4_w1d7_c3
- Domain 4, week 2, prefix `d4_w...` (26): d4_w2d1_c1, d4_w2d1_c2, d4_w2d1_c3, d4_w2d1_c4, d4_w2d2_c1, d4_w2d2_c2, d4_w2d2_c3, d4_w2d2_c4, d4_w2d3_c1, d4_w2d3_c2, d4_w2d3_c3, d4_w2d3_c4, d4_w2d4_c1, d4_w2d4_c2, d4_w2d4_c3, d4_w2d4_c4, d4_w2d5_c1, d4_w2d5_c2, d4_w2d5_c3, d4_w2d5_c4, d4_w2d6_c1, d4_w2d6_c2, d4_w2d6_c3, d4_w2d7_c1, d4_w2d7_c2, d4_w2d7_c3
- Domain 5, week 1, prefix `d5_w...` (21): d5_w1d1_c1, d5_w1d1_c2, d5_w1d1_c3, d5_w1d2_c1, d5_w1d2_c2, d5_w1d2_c3, d5_w1d3_c1, d5_w1d3_c2, d5_w1d3_c3, d5_w1d4_c1, d5_w1d4_c2, d5_w1d4_c3, d5_w1d5_c1, d5_w1d5_c2, d5_w1d5_c3, d5_w1d6_c1, d5_w1d6_c2, d5_w1d6_c3, d5_w1d7_c1, d5_w1d7_c2, d5_w1d7_c3
- Domain 5, week 2, prefix `d5_w...` (21): d5_w2d1_c1, d5_w2d1_c2, d5_w2d1_c3, d5_w2d2_c1, d5_w2d2_c2, d5_w2d2_c3, d5_w2d3_c1, d5_w2d3_c2, d5_w2d3_c3, d5_w2d4_c1, d5_w2d4_c2, d5_w2d4_c3, d5_w2d5_c1, d5_w2d5_c2, d5_w2d5_c3, d5_w2d6_c1, d5_w2d6_c2, d5_w2d6_c3, d5_w2d7_c1, d5_w2d7_c2, d5_w2d7_c3

## Appendix C. Week-3/4 day tasks referencing draft concepts (14 tasks, 21 references)

Current `requires_concepts` -> proposed same-slot bare substitution (R8-B step 2):

| Task ID | task_key | Day | Current requires_concepts | Proposed (same-slot bare) |
|---:|---|---|---|---|
| 18 | `py_w3d1_task_bank_account` | w3d1 | py_w3d1_class_blueprint | w3d1_c1 |
| 19 | `py_w3d2_task_temperature_property` | w3d2 | py_w3d2_methods_types, py_w3d2_encapsulation_properties | w3d2_c1, w3d2_c2 |
| 20 | `py_w3d3_task_employee_developer` | w3d3 | py_w3d3_inheritance_super | w3d3_c1 |
| 21 | `py_w3d4_task_storage_interface` | w3d4 | py_w3d4_polymorphism_duck_typing, py_w3d4_abstract_base_classes | w3d4_c1, w3d4_c2 |
| 22 | `py_w3d5_task_vector2d` | w3d5 | py_w3d5_dunder_representations, py_w3d5_dunder_operators | w3d5_c1, w3d5_c2 |
| 23 | `py_w3d6_task_library_engine` | w3d6 | py_w3d6_oop_system_design | w3d6_c1 |
| 24 | `py_w3d7_task_week3_synthesis` | w3d7 | py_w3d7_weekly_recap | w3d7_c1 |
| 25 | `py_w4d1_task_stream_word_count` | w4d1 | py_w4d1_file_io_basics, py_w4d1_context_managers_with | w4d1_c1, w4d1_c2 |
| 26 | `py_w4d2_task_json_config_merger` | w4d2 | py_w4d2_json_serialization | w4d2_c2 |
| 27 | `py_w4d3_task_custom_auth_exception` | w4d3 | py_w4d3_exception_handling, py_w4d3_custom_exceptions | w4d3_c1, w4d3_c2 |
| 28 | `py_w4d4_task_fibonacci_generator` | w4d4 | py_w4d4_comprehensions, py_w4d4_generators_yield | w4d4_c1, w4d4_c2 |
| 29 | `py_w4d5_task_double_result_decorator` | w4d5 | py_w4d5_first_class_functions, py_w4d5_function_decorators | w4d5_c1, w4d5_c2 |
| 30 | `py_w4d6_task_capstone_ledger` | w4d6 | py_w4d6_capstone_architecture | w4d6_c1 |
| 31 | `py_w4d7_task_month1_capstone_audit` | w4d7 | py_w4d7_month1_checkpoint | w4d7_c1 |

Unreferenced drafts (no task row): `py_w3d1_instance_vs_class_attr`, `py_w3d3_multiple_inheritance_mro`, `py_w4d2_csv_parsing`.

---

*End of R8 review. No database or code changes were made during this investigation; repairs in §8 require separate approval.*

## 9. Main-agent verification addendum (2026-12-13, post-R5)

Independently re-measured by the main agent on the live DB at post-R5 SHA `eae3dbea…a60` (`backend/.runtime/r7r8_verify.py`, read-only) — every load-bearing claim reproduces:

- **504** published D2 bare/`d2_` pairs share (day, order, title), and **504/504 have byte-identical `content_blocks`**. ✔ §1.1/§6
- Published (day, order) collision groups exist **only in Domain 2 (504)**; all other domains 0. ✔ §6
- Task `requires_concepts` references: **bare `w*` = 463, `d2_*` = 0** (draft §1.1 counts 462 within the w5–26 duplicate pool; the +1 is a bare reference outside that pool — immaterial to the keep-bare proposal). ✔ §1.1
- D2 legacy drafts `py_w3*/py_w4*` = **24**; published `py_w1*` = **7**. ✔ §1.2/§1.3
- `d3_w3d1_c1`: status `reviewed`, **4 blocks, 3,918 chars**. ✔ §4
- Archived = **257** (D1 27, D2 100, D3 40, D4 48, D5 42). ✔ §5
- **Exactly one** missing prerequisite target exists DB-wide: `py_v2_w1d4_lists` → `py_w1d3_default_keyword_args` (target absent). ✔ §1.3/R8-C

**Verdict: the draft's classifications and §8 proposals stand as written. No R8 repair was executed** — dedup archiving (R8-A), draft rewiring/archiving (R8-B), the one-edge prereq fix (R8-C) and editorial completion of `d3_w3d1_c1` (R8-D) each remain gated on separate approval, with the preconditions and post-change counts in §8.6.
