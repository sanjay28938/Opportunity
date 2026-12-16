# R6 Resource Traceability Report (2026-12-13)

**Result: R6 COMPLETE for traceability & licence pinning — every real external URL used in lessons is registered (119/119), both directions reconciled; 132 registry rows had licences pinned from primary pages fetched 2026-12-13; URL liveness rechecked (119/119 live); an `accessibility_notes` field was added (335/335 rows). 89 rows (34 URLs, mostly proprietary/mixed publisher documentation) remain explicitly licence-pending and link-only. No database writes were made in R6 (live DB SHA unchanged).**

## Method & honesty note
- Census script `backend/.runtime/r6_census.py` (live DB `mode=ro`) extracted every URL from `concepts.content_blocks` and compared it with `docs/RESOURCE_REGISTRY.csv` in both directions (domain/week/day/concept level).
- Liveness recheck `backend/.runtime/r6_url_recheck.py`: all 119 unique registry URLs fetched 2026-12-13 (118 HTTP 2xx/3xx directly; `https://www.kaggle.com/learn` returns 404 to HEAD but **200 to GET** — verified, not broken).
- Licence pinning used **direct fetches of primary licence pages** (project `LICENSE` files / official copyright pages) on 2026-12-13 — no licence was asserted from memory. Where a fetch showed no reuse grant (12factor.net) or returned nothing usable (matplotlib.org), the row was pinned as excluded/link-only or left pending respectively — never guessed.
- **ECC skills were not used**: no ECC skill package is installed in this environment (available skills: Browser, OpenCode, Report). All R6 verification was done with local scripts and direct primary-page fetches by the main agent.

## Coverage reconciliation (DB ↔ registry)
- DB lesson URLs: **124 unique** (all referenced from published concepts). Registry URLs: **119 unique**, 335 rows.
- **Missing from registry: 5 — all placeholders, correctly absent:** `http://localhost:3000`, `http://localhost:8000`, `https://api.example.com/items`, `https://api.example.com/status` (D3 code examples), `https://api.opportunity.ai/health` (D5 example). These are example endpoints inside lesson code, not external resources.
- **Registry-only (stale): 0.** Every registry URL is used in lessons; every registry `concept_id` exists in the DB (335/335).
- Per-domain published unique URLs vs registry rows: D1 35/35 · D2 33/33 · D3 42/38 (Δ = 4 placeholders above) · D4 22/22 · D5 38/37 (Δ = 1 placeholder) · D6 31/31 · D7 34/34 · D8 25/25 · D9 29/29 · D10 18/18 · D11 33/33 (alias domain tracked in the registry pending the R7 decision).
- `RES-D9-006` (Parquet, fixed in R4) verified present with the corrected `https://parquet.apache.org/docs/` URL in both DB lessons and registry; recheck live.

## Licence pinning (132 rows / 27 publisher groups pinned 2026-12-13)
Platform posture is unchanged for every row — **link-only + original text**; pinning records exactly what reuse *would* require:

| Publisher group | Licence pinned | Rows |
|---|---|---:|
| docs.github.com | CC-BY-4.0 | 19 |
| OWASP Foundation | CC-BY-SA-4.0 (share-alike) | 9 |
| opentelemetry.io | CC-BY-4.0 | 9 |
| huggingface.co / www | Apache-2.0 | 11 |
| prometheus.io | Apache-2.0 | 8 |
| 12factor.net | All rights reserved (Salesforce) — **link-only, excluded from reuse** | 7 |
| pandas project | BSD-3-Clause | 5 |
| playwright.dev | Apache-2.0 | 5 |
| jestjs.io | MIT | 5 |
| expressjs.com | MIT | 5 |
| FastAPI | MIT | 4 |
| docs.ollama.com | MIT | 4 |
| python/langchain + docs.langchain | MIT | 6 |
| www.sqlite.org | Public domain | 4 |
| PyTorch Foundation | BSD-3-Clause | 3 |
| nodejs.org | MIT | 3 |
| docs.getdbt.com | Apache-2.0 | 3 |
| duckdb.org | MIT | 3 |
| numpy.org | BSD-3-Clause | 3 |
| www.selenium.dev | Apache-2.0 | 3 |
| Meta / React team | MIT | 2 |
| kubernetes.io | Apache-2.0 | 2 |
| docs.scipy.org | BSD-3-Clause | 2 |
| www.statsmodels.org | BSD-3-Clause | 2 |
| seaborn.pydata.org | BSD-3-Clause | 2 |
| www.tensorflow.org | Apache-2.0 | 2 |
| docs.pytest.org | MIT | 1 |

Evidence pages (fetched 2026-12-13): each project's repository `LICENSE`/`LICENSE.txt`/`LICENSE.md` on its primary GitHub repo (pandas-dev/pandas, fastapi/fastapi, pytorch/pytorch, huggingface/transformers, facebook/react, nodejs/node, dbt-labs/dbt-core, OWASP/CheatSheetSeries `LICENSE.md` (SPDX CC-BY-SA-4.0), github/docs, open-telemetry/opentelemetry.io, numpy/numpy, scipy/scipy, statsmodels/statsmodels, mwaskom/seaborn, duckdb/duckdb, jestjs/jest, expressjs/express, pytest-dev/pytest, langchain-ai/langchain, prometheus/prometheus, microsoft/playwright, kubernetes/kubernetes, tensorflow/tensorflow, SeleniumHQ/selenium, ollama/ollama), `https://www.sqlite.org/copyright.html` (public domain), and the 12factor.net homepage footer (“© Copyright Salesforce, Inc. All rights reserved”).

**Still licence-pending: 89 rows / 34 URLs** — learn.microsoft.com (9), cloud.google.com (7), developers.google.com (7), git-scm.com (7), aws.amazon.com (6), www.gnu.org (6), refactoring.guru (5), docs.cypress.io (5), www.freecodecamp.org (5), and 16 smaller groups (incl. matplotlib.org 4 — licence page returned no content on fetch; redis.io 4; leetcode.com 4). These are predominantly proprietary-terms or mixed-licence documentation; posture remains **link-only** until each publisher's terms are pinned in a follow-up batch. Previously pinned rows (MDN CC-BY-SA/CC0 29, PostgreSQL 10, PSF 7, ASF Apache 11+, W3C 6, BSD footer 5, Oracle/HIG/Material link-only groups) were left unchanged.

## Accessibility
New `accessibility_notes` column (335/335 rows): every registry URL was fetched over HTTP(S) **without authentication** on 2026-12-13, i.e. publicly reachable web documentation. No paywall, login wall, or DRM was encountered or bypassed anywhere in R6.

## Scaffolding gaps — assessed with counts, NOT executed in R6
Measured on live DB 2026-12-13 (for separate, clone-first batches):
- **`curriculum_units` missing for D5–D10 (156 rows).** D1–D4 units are curated editorial metadata (unit titles match weekday titles in only 1/104 cases; tier/hours/summary/visuals are authored). Generating 156 units requires original editorial authoring, not derivation — deferred as its own batch.
- **`prepare_items` empty on 1,078 published D1–D10 days** (D5 168; D6–D10 182 each) and **`recap_questions` empty on 1,414 days** (D1/D4/D5 168 each; D6–D10 182 each). Authoring these is content generation beyond traceability; deferred with counts.
- **`prerequisites` empty on 1,820 published roadmap concepts (182/domain, D1–D10).** Setting these changes curriculum relationships — requires an explicit mapping decision/approval; not changed silently.
- **6,194 published authored concepts carry zero external source links** (all published link-bearing concepts are the 2,002 roadmap concepts + 4 with example endpoints). The registry maps primaries to roadmap concepts; attaching source links inside authored lessons was excluded from R1 (no lesson-content change) and from R6 scope — recommended as a dedicated link-attachment batch using the now-pinned licences.
- **Semester/month columns still absent** (derived in UI layer) — product decision, unchanged.

## Files & hashes
- `docs/RESOURCE_REGISTRY.csv`: SHA-256 `57a2616d…fa1a` → `e469fbb5043dc8eae71a4b122b8325ceb80d8c8b3721ace874e137119978608c` (335 rows preserved; +1 column). Pre-R6 backup: `backend/.runtime/RESOURCE_REGISTRY_pre_r6.csv`.
- Evidence: `backend/.runtime/r6_census.py`, `r6_census.json`, `r6_url_recheck.py`, `r6_url_recheck.json`, `r6_update_registry.py`.
- **Live DB SHA-256 unchanged:** `eae3dbea317346f25d3714b1f12cbce63e80545dcbb61aa5dbfddf833c5cda60` (docs-only batch; no service stopped, Pilot untouched).

## Remaining / failed checks
- **Failed checks: none** for the executed scope. Remaining: 89 licence-pending rows (link-only stands) · scaffolding batches above (units/prepare/recap/prerequisites/authored-links/semester) · D11 registry rows (33) stay tracked pending R7.
