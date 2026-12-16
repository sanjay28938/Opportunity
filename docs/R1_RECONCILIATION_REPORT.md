# R1 Reconciliation Report — 5,300 unpublished authored vs 5,018 candidates (2026-12-13)

**Record-by-record evidence:** `docs/R1_RECONCILIATION.csv` (5,300 rows; live read-only census). **Live DB was NOT modified by R1** (validation on isolated clone only; live SHA still `905bd1d8…57c`, published concepts still 3,182).

## Exact reconciliation (identities verified by query)
5,300 unpublished authored = **5,018 Tier-A candidates** + **257 archived (excluded)** + **24 D2 legacy drafts (hold)** + **1 D3 reviewed (hold)**.
Non-archived pool = 5,043 = 5,018 + 24 + 1. The previously quoted "5,018" silently excluded the 25 holds; they are now dispositioned explicitly below.

| Domain | Tier-A publish | Hold | Archived (excluded) | Unpublished authored total |
|---|---|---|---|---|
| 1 Java | 504 draft (w3–26) | — | 27 | 531 |
| 2 Python | — | 24 draft `py_w*` (w3–4) | 100 | 124 |
| 3 Full Stack | 613 draft (w3–26) | 1 reviewed `d3_w3d1_c1` | 40 | 654 |
| 4 Data Analyst | 625 draft (w3–26) | — | 48 | 673 |
| 5 FDE | 546 authoring_only `fde_v2_*` (w1–26) | — | 42 (`d5_*` v1 set) | 588 |
| 6 Backend | 546 coming_soon (w1–26) | — | 0 | 546 |
| 7 Data Scientist | 546 coming_soon | — | 0 | 546 |
| 8 AI/ML | 546 coming_soon | — | 0 | 546 |
| 9 Data Engineer | 546 coming_soon | — | 0 | 546 |
| 10 UI/UX | 546 coming_soon | — | 0 | 546 |
| **Total** | **5,018** | **25** | **257** | **5,300** |

## Why the 25 are holds (evidence, not assumption)
- **D2 legacy drafts (24, `py_w3d1_class_blueprint` … `py_w4d7_month1_checkpoint`):** complete-looking lessons but a different (older, shorter: avg 3,558 chars, no `theory_deep_dive`) format; their days (D2 w3–4) already carry **7 published concepts/day** (two parallel authored sets `w*` + `d2_w*` with identical titles — a pre-existing duplication, R8), and their `order_index` values collide with those sets. Topics (OOP, file I/O) differ from the published w3–4 topics (list internals, hashing). Publishing as-is would interleave duplicates with ambiguous ordering → editorial decision required (renumber & publish as supplement, or retire). **Excluded from Tier-A.**
- **D3 reviewed (1, `d3_w3d1_c1` "Running JavaScript in the browser and in Node"):** structurally valid (4-block older format: theory/example/takeaway/program; has prerequisites + 2 Quick Checks) but the only non-standard status in the DB; its day-mates `c2–c4` are Tier-A drafts. Low-risk to publish with Tier-A, but kept as a labelled hold so the batch scope stays exactly 5,018. One-line follow-up if approved.

## Structural eligibility of Tier-A (all checked on live, read-only)
0 empty titles · 0 empty/unparseable `content_blocks` · 0 concepts on unpublished days/weeks · prerequisites present on 5,037/5,043 of the non-archived pool (Tier-A subset) · block census: points 5,042 / example 5,041 / theory 5,019 / program+visual 4,999 / takeaway 4,977 (pool-wide) · `order_index` = 1,2,3 with roadmap at 100 (matches existing published pattern in D1 w1–2).

## Clone validation (isolated, `.runtime/r1_clone.db` from post-R4 live)
- Applied exactly: `status→published` for authored rows in {draft, authoring_only, coming_soon} in domains 1,3,4,5,6,7,8,9,10 → **5,018 rows** (expected per-domain counts above, exact).
- Post: published total 8,200 (=3,182+5,018); remaining unpublished = archived 257 + draft 24 + reviewed 1 = 282; 8,200+282=8,482 ✓. Published authored/domain: D1 546, D2 1,050, D3 658, D4 668, D5–D10 546 ea.
- Per-day published: D1/D5–D10 exactly **4/day on all 182 days**; D3 4/day×70 + 5/day×112; D4 4×60 + 5×122; D2/D11 unchanged. **0 order_index collisions** in Tier-A domains.
- Integrity `ok`; FK unchanged (6 `task_hints` orphans, untouched); users/profiles/plans/plan_steps/questions/answers/tasks/hints/QC counts identical to source.
- Clone API (`:8011` copy): D6 w1d1, D5 w1d1, D1 w10d1 each 200 with all 4 published concept titles served; D3 w3d1 serves the 4 Tier-A/roadmap concepts and correctly **excludes** the held reviewed concept.
- Clone post SHA-256 `a31dd87e…0298`. Live SHA unchanged `905bd1d8…57c` (R1 not applied live).

## Effect on later batches (measured, for the gate)
Post-R1 zero-Quick-Check published concepts = **2,179** (roadmap 2,002 incl. alias D11 182; authored 177: D1 27, D2 36, D3 33, D4 39, D5 42 — the 42 are all `fde_v2_*`). Excluding alias D11, R2 scope on domains 1–10 = **1,997 concepts** lacking QC (1,820 roadmap + 177 authored). Recommendation: after R1, author QC first for the 177 authored main-path concepts + roadmap concepts of weeks 1–8, then complete — final R2 ordering needs your confirmation at that gate.

## Remaining issues
Holds need editorial decisions (D2 legacy set, D3 reviewed) · D2 pre-existing duplicate published pairs (`w*`/`d2_w*`, R8) · orphan hints (separate assessment) · R2/R3/R5/R6–R9 as scoped.

## Next approval gate
**Approve R1 live** (fresh backup → stop Main only → apply the identical 5,018-row transition → verify counts/integrity/browser → restart), optionally plus the 1 reviewed concept. Clone is ready and byte-verified; no other scope is bundled.
