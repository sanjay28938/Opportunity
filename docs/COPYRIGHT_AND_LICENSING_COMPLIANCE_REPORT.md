# Copyright & Licensing Compliance Report

**Date:** 2026-12-12 · **Posture audited:** live Main concept/task/assessment content (read-only) + the resource pool in `RESOURCE_REGISTRY.csv`. **Bottom line:** the platform's current practice — **original explanations written in-repo, external sources linked (not reproduced)** — is compliant. No copied text from books, paid courses, or proprietary tutorials was identified in sampled authored or roadmap content. Risks are *traceability* (authored concepts lack source attribution) and *future reuse discipline*, not existing infringement. No paywall/DRM/access restriction was bypassed anywhere in this audit; all fetched pages are publicly accessible official documentation.

## Licence evidence (primary-page verified 2026-12-12)

| Resource family | Licence | Permitted platform use | Attribution duty |
|---|---|---|---|
| Python documentation & code (docs.python.org) | PSF License v2; doc code examples (≥3.8.6) also Zero-Clause BSD* | Reuse/adapt allowed | Retain PSF copyright notice in any derivative; 0BSD code needs none |
| PostgreSQL documentation/software | PostgreSQL License (BSD/MIT-like)* | Reuse/adapt allowed | Retain copyright notice + licence paragraphs in copies |
| scikit-learn documentation/code | BSD License (docs footer)* | Reuse/adapt allowed | Retain copyright/disclaimer in redistributions |
| Apache projects (Airflow, Spark, Kafka, Parquet) | Apache License 2.0 (ASF site licence verified on parquet.apache.org footer; Airflow site © ASF)* | Reuse/adapt allowed | Include licence + NOTICE attributions; mark changed files |
| MDN Web Docs documentation | CC-BY-SA v2.5 or later* | Reuse allowed **share-alike** | Attribute title + link + “Mozilla Contributors”; derivatives must be CC-BY-SA — **platform therefore does not adapt MDN text; links + original writing only** |
| MDN code samples | CC0 (≥2010-08-20) / MIT (earlier)* | Reuse allowed | CC0: none; MIT (pre-2010): date/author notice |

## Pending pin (link-only until primary licence page verified — nothing assumed)

pandas, FastAPI, PyTorch, Hugging Face docs, react.dev, Node.js docs, dbt docs, OWASP Cheat Sheets, 12factor.net, statsmodels. These are already only *linked* from roadmap concepts; batch R1/R6 pins each licence from its primary page before any reuse. (General-knowledge licence names were deliberately **not** asserted in `RESOURCE_REGISTRY.csv`.)

## Excluded from reuse (link/reference only — all rights reserved / publisher terms)

Nielsen Norman Group articles (253 roadmap links — the largest excluded set; value retained as further-reading links, zero text/diagram reproduction), Kaggle, Mode SQL Tutorial, SQLBolt, Snowflake documentation, Docker documentation, Apple Human Interface Guidelines, Material Design (m3.material.io), Oracle documentation text, Interaction Design Foundation, and any course/video/book content. Accessing them is free; reproducing is not permitted — the platform writes original explanations instead, per brief.

## Content provenance findings

- **Roadmap concepts (2,002 published):** original template text written for the platform + Markdown links/titles to official docs. Titles/linkage are not protected expression at this scale; no body text reproduced. Compliant.
- **Authored concepts (sampled across draft/coming_soon/published):** original multi-block lessons (theory, examples, visuals) authored in-repo in prior phases; no source text identified. *Gap:* zero external links/attribution metadata — provenance cannot be demonstrated per concept. R1 adds source mapping (official reference per concept) as metadata; this documents influence without copying.
- **Diagnostic bank (domains 5–10, authored this programme):** original questions/options/explanations; compliant. Domains 1–4 bank pre-existing; sampled items coherent; full provenance/key audit = batch R9.
- **Tasks/Quick Checks:** fields complete; sampled task statements are platform-original templates. R2/R3 authoring must remain original (no lifting stems from tutorials/exam dumps).

## Standing rules for repair batches R1–R9

1. Link freely; reproduce only where the registry row says reuse-with-attribution **and** the licence was primary-verified.
2. Never adapt MDN prose (share-alike contaminates platform licensing) — paraphrase-free original writing + link.
3. Keep ASF/NOTICE attributions and PSF/PostgreSQL/BSD notices wherever their material is genuinely reused (expected: near-zero; links suffice).
4. Record licence + verification date in `RESOURCE_REGISTRY.csv` before any new mapping ships.
5. No paywall/DRM circumvention; no scraped course content; no “close paraphrase” of protected text.

## Residual risks

Unpinned licences (8 families) if editors over-eagerly reuse; NN/g/Kaggle link volume could drift into summaries that effectively reproduce conclusions — keep summaries original and brief; authored-set provenance until R1 mapping lands. None of these is a current violation.
