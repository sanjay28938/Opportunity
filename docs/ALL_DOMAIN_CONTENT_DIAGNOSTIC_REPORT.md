# All-Domain Content Diagnostic Report (10 domains × semester/month/week/day)

**Date:** 2026-12-12 · Read-only audit of live Main DB (`mode=ro`); evidence `backend/.runtime/platform_audit_results.json`. Structural note: the schema has **no semester or month columns** on `curriculum_weeks`/`curriculum_days`. The product model is a 26-week semester set per domain (onboarding derives BCA/MCA remaining-semester sets and a Month/Week label in the UI; `curriculum_units` carries unit metadata for D1–D4 only). This report therefore audits the ground-truth lattice — domain → week (1–26) → day (1–7) — and records semester/month as *derived presentation*, flagging the missing DB-level traceability as a P2 gap (F7 in `PLATFORM_RESOURCE_GAP_AUDIT.md`).

## Lattice verification (all domains)

- Weeks: 26/26 published present per domain (11 DB domains incl. alias 11) — **no missing week numbers**; titles/goals populated (0 empty).
- Days: 182/182 published per domain, exactly 7 per week in all 286 weeks; day titles populated (0 empty).
- Concepts: 0 empty and 0 unparseable `content_blocks` across 8,482 concepts; every published week has ≥1 published concept.
- Roadmap ID→domain mapping: 0 mismatches (2,002 concepts).
- Domain isolation: no cross-domain concept/diagnostic mapping defects found (see assessment audit); Q1 samples per domain in live browser runs were domain-specific.

## Per-domain diagnostic table

| Domain | Published concepts (authored / roadmap) | Authored unpublished | Published/day profile | Zero-QC published | Tasks on publ. days | Hints missing | Units | Day scaffolding gaps |
|---|---|---|---|---|---|---|---|---|
| 1 Java Developer | 224 (42 / 182) | draft 504, archived 27 | 168 d×1; 14 d×4 (wks 1–2 only authored) | 209/224 | all days ≥1 | incl. in 1,246 total | 26 | recap empty 168 d |
| 2 Python Developer | 1,232 (1,050 / 182) | draft 24, archived 100 | 168 d×7; 14 d×4 | 218/1,232 | all days ≥1 | incl. | 26 | none |
| 3 Full Stack Web Developer | 227 (45 / 182) | draft 613, archived 40, reviewed 1 | 168 d×1; 11 d×4, 3 d×5 | 215/227 | all days ≥1 | incl. | 26 | none |
| 4 Data Analyst | 225 (43 / 182) | draft 625, archived 48 | 168 d×1; 13 d×4, 1 d×5 | 221/225 | all days ≥1 | incl. | 26 | recap empty 168 d |
| 5 Forward Deployed Engineer | 182 (0 / 182) | authoring_only 546, archived 42 | 182 d×1 | 182/182 | all days ≥1 | incl. | 0 | prepare+recap empty 168 d |
| 6 Backend Developer | 182 (0 / 182) | coming_soon 546 | 182 d×1 | 182/182 | all days ≥1 | incl. | 0 | prepare+recap empty 182 d |
| 7 Data Scientist | 182 (0 / 182) | coming_soon 546 | 182 d×1 | 182/182 | all days ≥1 | incl. | 0 | prepare+recap empty 182 d |
| 8 AI/ML Engineer | 182 (0 / 182) | coming_soon 546 | 182 d×1 | 182/182 | all days ≥1 | incl. | 0 | prepare+recap empty 182 d |
| 9 Data Engineer | 182 (0 / 182) | coming_soon 546 | 182 d×1 | 182/182 | all days ≥1 | incl. | 0 | prepare+recap empty 182 d |
| 10 UI/UX Designer | 182 (0 / 182) | coming_soon 546 | 182 d×1 | 182/182 | all days ≥1 | incl. | 0 | prepare+recap empty 182 d |
| (11 AI Engineer alias) | 182 (0 / 182) | — | 182 d×1 | 182/182 | **0 on all days** | all | 0 | prepare+recap empty 182 d |

## Progression assessment (beginner → mastery)

- **Difficulty fields** exist on concepts (roadmap: basic wks 1–4 / intermediate 5–16 / advanced 17–26 pattern verified at seed time for D9; authored sets carry their own difficulty/tier). The *visible* progression in D5–D10 is therefore the roadmap difficulty ramp over templated text — structurally sound, pedagogically thin (F2).
- **Prerequisites:** empty on all 2,002 roadmap concepts and 4 authored-published → dependency graph is not machine-traceable on the visible path. Authored unpublished sets retain richer internal structure (sampled: 6-block lessons with key terms/mistakes), so R1 must preserve/verify their prerequisite fields during promotion.
- **Visual support:** 1,180 published concepts are flagged `visual_needed`; roadmap concepts are `visual_waived` (2,002) with reason recorded (authoritative-text topics). Authored sets include `visual` blocks (6,262 across all statuses) — publish QA should confirm visual blocks render for promoted concepts.
- **Semester outcomes:** with no semester column, “semester completion” is defined by the UI's derived sets over weeks 1–26. Content-wise every derived set has full week/day coverage; the gap is traceability (F7), not coverage.

## Per-domain narrative

1. **Java Developer** — Weeks 1–2 authored-published (rich); weeks 3–26 roadmap-only with 504 complete drafts waiting. Publish R1 weeks 3→26. Recap scaffolding missing on 168 days.
2. **Python Developer** — Reference implementation: 1,050 authored published (7/day most days), no scaffolding gaps. Remaining: 218 published concepts without Quick Checks (likely roadmap set), 544 duplicate-title groups to review in presentation.
3. **Full Stack Web Developer** — As Java (weeks 1–2 authored; 613 drafts). No prepare/recap gaps.
4. **Data Analyst** — As Java (625 drafts; sole domain with a milestone-exam row). Recap gap 168 days.
5. **Forward Deployed Engineer** — Roadmap-only visible; 546 `authoring_only` complete lessons unpublished; units absent; scaffolding empty 168 days.
6. **Backend Developer** — Roadmap-only; 546 `coming_soon` lessons unpublished; no units/scaffolding. (Diagnostics live since activation.)
7. **Data Scientist** — Same profile as Backend.
8. **AI/ML Engineer** — Same profile; additionally the DB alias domain 11 mirrors it without tasks (F8 decision needed).
9. **Data Engineer** — Same profile + the one broken Parquet URL in 20 concepts (F6/R4). Day-1 lesson rendering of seeded concepts was browser-verified in the activation phase.
10. **UI/UX Designer** — Same profile; diagnostic per-skill balance thinnest (min 1 question/skill, R9).

## Conclusion

Coverage is complete at the lattice level and the authored *substance* exists in the DB for every week of every domain — the defect is **publication and assessment scaffolding**, not missing authoring. Repairs R1–R3 (publish + Quick Checks + hints) address the student-visible thinness; R4–R9 tidy integrity, exams, units and traceability. Nothing in this report required — or received — a DB write.
