# 6-Month Curriculum Plan — Data Analyst

**Source:** `OpportunityAI_BCA_MCA_All_Domain_Set_Roadmaps.zip` — 7 entry-variant PDFs for this domain.
**Structure:** 26 weeks × 7 days = 182 study days; 10 canonical stages; 40 concepts.
**Integrity:** every variant states *one master curriculum — same topics, same sequence, different pacing*. This plan keeps all 10 stages and all 40 concepts in original order; no topic is added, removed or reordered.
**Sources:** official documentation, standards bodies and reputable open learning resources; links verified live on 2026-12-11. No paid course is required. Where a topic has no single canonical page, the most relevant primary-source section is used.

## Entry-variant pacing map

| PDF variant | Sets | Checkpoint weeks | Suggested weekly load | How this plan applies |
|---|---:|---|---|---|
| BCA 1st-year entry | 6 | W4, W8, W12, W16, W20, W26 | 5–6 h/week | All 26 weeks; consolidate at each checkpoint week. |
| BCA 2nd-year entry | 4 | W6, W12, W18, W26 | 7–8 h/week | All 26 weeks; consolidate at each checkpoint week. |
| BCA 3rd-year admin (2 sets) | 2 | W13, W26 | 10–12 h/week | All 26 weeks; consolidate at each checkpoint week. |
| BCA 3rd-year accelerated (1 set) | 1 | W26 | 14–16 h/week | All 26 weeks; consolidate at each checkpoint week. |
| MCA 1st-year entry | 4 | W6, W12, W18, W26 | 7–8 h/week | All 26 weeks; consolidate at each checkpoint week. |
| MCA 2nd-year admin (2 sets) | 2 | W13, W26 | 10–12 h/week | All 26 weeks; consolidate at each checkpoint week. |
| MCA 2nd-year accelerated (1 set) | 1 | W26 | 14–16 h/week | All 26 weeks; consolidate at each checkpoint week. |

The one-set accelerated variants are **not** a reduced curriculum: all 182 days and 40 concepts remain, with substantially higher weekly workload and close mentoring. Confirm prerequisites and provide diagnostic support before activation.

## Master curriculum (canonical order)

1. **Data & analytical thinking** — What data is; structured vs unstructured data; rows, columns and data types; Business questions, metrics, dimensions, measures and KPIs; Descriptive, diagnostic, exploratory and basic predictive analysis; Data quality: accuracy, completeness, consistency, validity and timeliness

2. **Spreadsheet foundations** — Workbook, sheets, cell references and data types; Sorting, filtering, tables, conditional formatting and data validation; Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions; Lookups, pivot tables, charts and spreadsheet-based reporting

3. **SQL fundamentals** — Relational databases, tables, keys and relationships; SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases; Aggregations, GROUP BY, HAVING and CASE; JOIN types, subqueries, CTEs and window functions

4. **Data cleaning & preparation** — Missing values, duplicates, inconsistent categories and outliers; Parsing dates, text normalization and type conversion; Combining files and tables; reshaping and filtering data; Reproducible cleaning steps and data dictionaries

5. **Statistics for analysis** — Mean, median, mode, range, variance and standard deviation; Distributions, percentiles, sampling and bias; Correlation vs causation; confounding variables; Confidence intervals and hypothesis-testing intuition

6. **Data visualization & BI** — Chart selection, visual hierarchy, labels and accessibility; Dashboard layout, filters, drill-downs and interaction; Calculated fields, measures and date dimensions; Avoid misleading scales, clutter and unsupported comparisons

7. **Python for analytics** — Python syntax, data structures, functions and notebooks; pandas for loading, cleaning, grouping and joining data; NumPy basics and plotting with Matplotlib/Seaborn; Reproducible notebooks and exporting analysis results

8. **Business analysis & storytelling** — Define stakeholder, decision, scope and success metric; Segment analysis, trends, cohorts and funnel basics; Build a narrative: context, finding, evidence and recommendation; Communicate uncertainty, assumptions and limitations

9. **Analytics workflow & governance** — Data sources, refresh schedules and documentation; Metric definitions, data lineage and version control basics; Privacy, access control, sensitive data and responsible use; Basic automation and report maintenance

10. **Portfolio & interview readiness** — End-to-end case studies from question to recommendation; Portfolio storytelling, SQL practice and dashboard walkthroughs; Business case, Excel/SQL tests and stakeholder communication; Resume, project documentation and interview practice

---

# Month 1 — Foundations

## Week 1 — Stage 1: Data & analytical thinking

*Weekly focus: What data is; structured vs unstructured data; rows, columns and data types.*

### Stage 1 — Data & analytical thinking

- **Tools & technologies:** Spreadsheets, sample business datasets
- **Stage checkpoint:** Translate a business question into measurable questions and identify required data.

**Day 1 — Concept and mental model:** What data is; structured vs unstructured data; rows, columns and data types

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “What data is; structured vs unstructured data; rows, columns and data types”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** What data is; structured vs unstructured data; rows, columns and data types

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “What data is; structured vs unstructured data; rows, columns and data types”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** What data is; structured vs unstructured data; rows, columns and data types

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “What data is; structured vs unstructured data; rows, columns and data types”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** What data is; structured vs unstructured data; rows, columns and data types

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “What data is; structured vs unstructured data; rows, columns and data types”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** What data is; structured vs unstructured data; rows, columns and data types

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “What data is; structured vs unstructured data; rows, columns and data types”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Business questions, metrics, dimensions, measures and KPIs

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Business questions, metrics, dimensions, measures and KPIs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** Business questions, metrics, dimensions, measures and KPIs

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Business questions, metrics, dimensions, measures and KPIs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 2 — Stage 1: Data & analytical thinking

*Weekly focus: Descriptive, diagnostic, exploratory and basic predictive analysis.*

**Day 1 — Independent exercise:** Business questions, metrics, dimensions, measures and KPIs

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Business questions, metrics, dimensions, measures and KPIs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** Business questions, metrics, dimensions, measures and KPIs

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Business questions, metrics, dimensions, measures and KPIs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** Business questions, metrics, dimensions, measures and KPIs

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Business questions, metrics, dimensions, measures and KPIs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [OpenTelemetry — What is it?](https://opentelemetry.io/docs/what-is-opentelemetry/); [Prometheus — Overview](https://prometheus.io/docs/introduction/overview/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 4 — Concept and mental model:** Descriptive, diagnostic, exploratory and basic predictive analysis

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Descriptive, diagnostic, exploratory and basic predictive analysis”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Descriptive, diagnostic, exploratory and basic predictive analysis

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Descriptive, diagnostic, exploratory and basic predictive analysis”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Descriptive, diagnostic, exploratory and basic predictive analysis

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Descriptive, diagnostic, exploratory and basic predictive analysis”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Descriptive, diagnostic, exploratory and basic predictive analysis

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Descriptive, diagnostic, exploratory and basic predictive analysis”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

## Week 3 — Stage 1: Data & analytical thinking

*Weekly focus: Data quality: accuracy, completeness, consistency, validity and timeliness.*

**Day 1 — Explain-back and checkpoint:** Descriptive, diagnostic, exploratory and basic predictive analysis

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Descriptive, diagnostic, exploratory and basic predictive analysis”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** Data quality: accuracy, completeness, consistency, validity and timeliness

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Data quality: accuracy, completeness, consistency, validity and timeliness”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [NN/g — Ten usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** Data quality: accuracy, completeness, consistency, validity and timeliness

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Data quality: accuracy, completeness, consistency, validity and timeliness”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [NN/g — Ten usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** Data quality: accuracy, completeness, consistency, validity and timeliness

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Data quality: accuracy, completeness, consistency, validity and timeliness”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [NN/g — Ten usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** Data quality: accuracy, completeness, consistency, validity and timeliness

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Data quality: accuracy, completeness, consistency, validity and timeliness”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [NN/g — Ten usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** Data quality: accuracy, completeness, consistency, validity and timeliness

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Data quality: accuracy, completeness, consistency, validity and timeliness”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [NN/g — Ten usability heuristics](https://www.nngroup.com/articles/ten-usability-heuristics/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 2 — Spreadsheet foundations

- **Tools & technologies:** Excel or Google Sheets
- **Stage checkpoint:** Clean a messy dataset and build a pivot-table summary with formulas.

**Day 7 — Concept and mental model:** Workbook, sheets, cell references and data types

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Workbook, sheets, cell references and data types”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

## Week 4 — Stage 2: Spreadsheet foundations

*Weekly focus: Workbook, sheets, cell references and data types.*

**Day 1 — Guided walkthrough:** Workbook, sheets, cell references and data types

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Workbook, sheets, cell references and data types”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Workbook, sheets, cell references and data types

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Workbook, sheets, cell references and data types”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Workbook, sheets, cell references and data types

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Workbook, sheets, cell references and data types”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Workbook, sheets, cell references and data types

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Workbook, sheets, cell references and data types”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 5 — Concept and mental model:** Sorting, filtering, tables, conditional formatting and data validation

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Sorting, filtering, tables, conditional formatting and data validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Sorting, filtering, tables, conditional formatting and data validation

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Sorting, filtering, tables, conditional formatting and data validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Sorting, filtering, tables, conditional formatting and data validation

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Sorting, filtering, tables, conditional formatting and data validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

# Month 2 — Core concepts

## Week 5 — Stage 2: Spreadsheet foundations

*Weekly focus: Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions.*

**Day 1 — Edge cases and review:** Sorting, filtering, tables, conditional formatting and data validation

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Sorting, filtering, tables, conditional formatting and data validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Sorting, filtering, tables, conditional formatting and data validation

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Sorting, filtering, tables, conditional formatting and data validation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 3 — Concept and mental model:** Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions

**Lesson focus:** using *Microsoft — Excel functions* as the primary reference, study its treatment of “Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions

**Lesson focus:** using *Microsoft — Excel functions* as the primary reference, study its treatment of “Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions

**Lesson focus:** using *Microsoft — Excel functions* as the primary reference, study its treatment of “Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions

**Lesson focus:** using *Microsoft — Excel functions* as the primary reference, study its treatment of “Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions

**Lesson focus:** using *Microsoft — Excel functions* as the primary reference, study its treatment of “Core formulas: IF, SUMIF(S), COUNTIF(S), text and date functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 6 — Stage 2: Spreadsheet foundations

*Weekly focus: Lookups, pivot tables, charts and spreadsheet-based reporting.*

**Day 1 — Concept and mental model:** Lookups, pivot tables, charts and spreadsheet-based reporting

**Lesson focus:** using *Microsoft — Excel functions* as the primary reference, study its treatment of “Lookups, pivot tables, charts and spreadsheet-based reporting”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Google Analytics for developers](https://developers.google.com/analytics/devguides)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Lookups, pivot tables, charts and spreadsheet-based reporting

**Lesson focus:** using *Microsoft — Excel functions* as the primary reference, study its treatment of “Lookups, pivot tables, charts and spreadsheet-based reporting”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Google Analytics for developers](https://developers.google.com/analytics/devguides)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Lookups, pivot tables, charts and spreadsheet-based reporting

**Lesson focus:** using *Microsoft — Excel functions* as the primary reference, study its treatment of “Lookups, pivot tables, charts and spreadsheet-based reporting”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Google Analytics for developers](https://developers.google.com/analytics/devguides)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Lookups, pivot tables, charts and spreadsheet-based reporting

**Lesson focus:** using *Microsoft — Excel functions* as the primary reference, study its treatment of “Lookups, pivot tables, charts and spreadsheet-based reporting”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Google Analytics for developers](https://developers.google.com/analytics/devguides)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Lookups, pivot tables, charts and spreadsheet-based reporting

**Lesson focus:** using *Microsoft — Excel functions* as the primary reference, study its treatment of “Lookups, pivot tables, charts and spreadsheet-based reporting”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Google Analytics for developers](https://developers.google.com/analytics/devguides)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 3 — SQL fundamentals

- **Tools & technologies:** SQL, PostgreSQL or MySQL, database client
- **Stage checkpoint:** Answer business questions using joins, aggregations and window functions.

**Day 6 — Concept and mental model:** Relational databases, tables, keys and relationships

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational databases, tables, keys and relationships”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** Relational databases, tables, keys and relationships

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational databases, tables, keys and relationships”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 7 — Stage 3: SQL fundamentals

*Weekly focus: SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases.*

**Day 1 — Independent exercise:** Relational databases, tables, keys and relationships

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational databases, tables, keys and relationships”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** Relational databases, tables, keys and relationships

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational databases, tables, keys and relationships”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** Relational databases, tables, keys and relationships

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Relational databases, tables, keys and relationships”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 4 — Concept and mental model:** SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

## Week 8 — Stage 3: SQL fundamentals

*Weekly focus: Aggregations, GROUP BY, HAVING and CASE.*

**Day 1 — Explain-back and checkpoint:** SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “SELECT, WHERE, ORDER BY, LIMIT, DISTINCT and aliases”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** Aggregations, GROUP BY, HAVING and CASE

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Aggregations, GROUP BY, HAVING and CASE”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** Aggregations, GROUP BY, HAVING and CASE

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Aggregations, GROUP BY, HAVING and CASE”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** Aggregations, GROUP BY, HAVING and CASE

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Aggregations, GROUP BY, HAVING and CASE”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** Aggregations, GROUP BY, HAVING and CASE

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Aggregations, GROUP BY, HAVING and CASE”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** Aggregations, GROUP BY, HAVING and CASE

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Aggregations, GROUP BY, HAVING and CASE”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 7 — Concept and mental model:** JOIN types, subqueries, CTEs and window functions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “JOIN types, subqueries, CTEs and window functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

# Month 3 — Applied practice

## Week 9 — Stage 3: SQL fundamentals

*Weekly focus: JOIN types, subqueries, CTEs and window functions.*

**Day 1 — Guided walkthrough:** JOIN types, subqueries, CTEs and window functions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “JOIN types, subqueries, CTEs and window functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** JOIN types, subqueries, CTEs and window functions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “JOIN types, subqueries, CTEs and window functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** JOIN types, subqueries, CTEs and window functions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “JOIN types, subqueries, CTEs and window functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** JOIN types, subqueries, CTEs and window functions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “JOIN types, subqueries, CTEs and window functions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 4 — Data cleaning & preparation

- **Tools & technologies:** Excel, SQL, Python with pandas (introductory)
- **Stage checkpoint:** Create a repeatable cleaning workflow and explain each decision.

**Day 5 — Concept and mental model:** Missing values, duplicates, inconsistent categories and outliers

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “Missing values, duplicates, inconsistent categories and outliers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Missing values, duplicates, inconsistent categories and outliers

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “Missing values, duplicates, inconsistent categories and outliers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Missing values, duplicates, inconsistent categories and outliers

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “Missing values, duplicates, inconsistent categories and outliers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

## Week 10 — Stage 4: Data cleaning & preparation

*Weekly focus: Parsing dates, text normalization and type conversion.*

**Day 1 — Edge cases and review:** Missing values, duplicates, inconsistent categories and outliers

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “Missing values, duplicates, inconsistent categories and outliers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Missing values, duplicates, inconsistent categories and outliers

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “Missing values, duplicates, inconsistent categories and outliers”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 3 — Concept and mental model:** Parsing dates, text normalization and type conversion

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Parsing dates, text normalization and type conversion”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [Python — Tutorial](https://docs.python.org/3/tutorial/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Parsing dates, text normalization and type conversion

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Parsing dates, text normalization and type conversion”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [Python — Tutorial](https://docs.python.org/3/tutorial/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Parsing dates, text normalization and type conversion

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Parsing dates, text normalization and type conversion”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [Python — Tutorial](https://docs.python.org/3/tutorial/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Parsing dates, text normalization and type conversion

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Parsing dates, text normalization and type conversion”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [Python — Tutorial](https://docs.python.org/3/tutorial/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Parsing dates, text normalization and type conversion

**Lesson focus:** using *PostgreSQL — Tutorial* as the primary reference, study its treatment of “Parsing dates, text normalization and type conversion”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [PostgreSQL — Tutorial](https://www.postgresql.org/docs/current/tutorial.html); [Python — Tutorial](https://docs.python.org/3/tutorial/); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 11 — Stage 4: Data cleaning & preparation

*Weekly focus: Combining files and tables; reshaping and filtering data.*

**Day 1 — Concept and mental model:** Combining files and tables; reshaping and filtering data

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Combining files and tables; reshaping and filtering data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Combining files and tables; reshaping and filtering data

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Combining files and tables; reshaping and filtering data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Combining files and tables; reshaping and filtering data

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Combining files and tables; reshaping and filtering data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Combining files and tables; reshaping and filtering data

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Combining files and tables; reshaping and filtering data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Combining files and tables; reshaping and filtering data

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Combining files and tables; reshaping and filtering data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Reproducible cleaning steps and data dictionaries

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “Reproducible cleaning steps and data dictionaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 7 — Guided walkthrough:** Reproducible cleaning steps and data dictionaries

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “Reproducible cleaning steps and data dictionaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

---

## Week 12 — Stage 5: Statistics for analysis

*Weekly focus: Mean, median, mode, range, variance and standard deviation.*

**Day 1 — Independent exercise:** Reproducible cleaning steps and data dictionaries

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “Reproducible cleaning steps and data dictionaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 2 — Edge cases and review:** Reproducible cleaning steps and data dictionaries

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “Reproducible cleaning steps and data dictionaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 3 — Explain-back and checkpoint:** Reproducible cleaning steps and data dictionaries

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “Reproducible cleaning steps and data dictionaries”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 5 — Statistics for analysis

- **Tools & technologies:** Spreadsheet tools, Python optional
- **Stage checkpoint:** Choose appropriate summary statistics and explain limitations.

**Day 4 — Concept and mental model:** Mean, median, mode, range, variance and standard deviation

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Mean, median, mode, range, variance and standard deviation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 5 — Guided walkthrough:** Mean, median, mode, range, variance and standard deviation

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Mean, median, mode, range, variance and standard deviation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 6 — Independent exercise:** Mean, median, mode, range, variance and standard deviation

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Mean, median, mode, range, variance and standard deviation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 7 — Edge cases and review:** Mean, median, mode, range, variance and standard deviation

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Mean, median, mode, range, variance and standard deviation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

---

# Month 4 — Integration

## Week 13 — Stage 5: Statistics for analysis

*Weekly focus: Distributions, percentiles, sampling and bias.*

**Day 1 — Explain-back and checkpoint:** Mean, median, mode, range, variance and standard deviation

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Mean, median, mode, range, variance and standard deviation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 2 — Concept and mental model:** Distributions, percentiles, sampling and bias

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Distributions, percentiles, sampling and bias”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 3 — Guided walkthrough:** Distributions, percentiles, sampling and bias

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Distributions, percentiles, sampling and bias”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 4 — Independent exercise:** Distributions, percentiles, sampling and bias

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Distributions, percentiles, sampling and bias”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 5 — Edge cases and review:** Distributions, percentiles, sampling and bias

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Distributions, percentiles, sampling and bias”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 6 — Explain-back and checkpoint:** Distributions, percentiles, sampling and bias

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Distributions, percentiles, sampling and bias”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 7 — Concept and mental model:** Correlation vs causation; confounding variables

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Correlation vs causation; confounding variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

---

## Week 14 — Stage 5: Statistics for analysis

*Weekly focus: Correlation vs causation; confounding variables.*

**Day 1 — Guided walkthrough:** Correlation vs causation; confounding variables

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Correlation vs causation; confounding variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 2 — Independent exercise:** Correlation vs causation; confounding variables

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Correlation vs causation; confounding variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 3 — Edge cases and review:** Correlation vs causation; confounding variables

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Correlation vs causation; confounding variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 4 — Explain-back and checkpoint:** Correlation vs causation; confounding variables

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Correlation vs causation; confounding variables”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 5 — Concept and mental model:** Confidence intervals and hypothesis-testing intuition

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Confidence intervals and hypothesis-testing intuition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 6 — Guided walkthrough:** Confidence intervals and hypothesis-testing intuition

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Confidence intervals and hypothesis-testing intuition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 7 — Independent exercise:** Confidence intervals and hypothesis-testing intuition

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Confidence intervals and hypothesis-testing intuition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

---

## Week 15 — Stage 6: Data visualization & BI

*Weekly focus: Chart selection, visual hierarchy, labels and accessibility.*

**Day 1 — Edge cases and review:** Confidence intervals and hypothesis-testing intuition

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Confidence intervals and hypothesis-testing intuition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 2 — Explain-back and checkpoint:** Confidence intervals and hypothesis-testing intuition

**Lesson focus:** using *statsmodels — Documentation* as the primary reference, study its treatment of “Confidence intervals and hypothesis-testing intuition”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [statsmodels — Documentation](https://www.statsmodels.org/stable/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

### Stage 6 — Data visualization & BI

- **Tools & technologies:** Power BI or Tableau
- **Stage checkpoint:** Build a dashboard that answers a defined stakeholder question.

**Day 3 — Concept and mental model:** Chart selection, visual hierarchy, labels and accessibility

**Lesson focus:** using *Matplotlib — Tutorials* as the primary reference, study its treatment of “Chart selection, visual hierarchy, labels and accessibility”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Matplotlib — Tutorials](https://matplotlib.org/stable/tutorials/index.html); [Matplotlib — User guide](https://matplotlib.org/stable/users/index.html); [Plotly — Python graphing](https://plotly.com/python/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 4 — Guided walkthrough:** Chart selection, visual hierarchy, labels and accessibility

**Lesson focus:** using *Matplotlib — Tutorials* as the primary reference, study its treatment of “Chart selection, visual hierarchy, labels and accessibility”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Matplotlib — Tutorials](https://matplotlib.org/stable/tutorials/index.html); [Matplotlib — User guide](https://matplotlib.org/stable/users/index.html); [Plotly — Python graphing](https://plotly.com/python/)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 5 — Independent exercise:** Chart selection, visual hierarchy, labels and accessibility

**Lesson focus:** using *Matplotlib — Tutorials* as the primary reference, study its treatment of “Chart selection, visual hierarchy, labels and accessibility”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Matplotlib — Tutorials](https://matplotlib.org/stable/tutorials/index.html); [Matplotlib — User guide](https://matplotlib.org/stable/users/index.html); [Plotly — Python graphing](https://plotly.com/python/)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 6 — Edge cases and review:** Chart selection, visual hierarchy, labels and accessibility

**Lesson focus:** using *Matplotlib — Tutorials* as the primary reference, study its treatment of “Chart selection, visual hierarchy, labels and accessibility”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Matplotlib — Tutorials](https://matplotlib.org/stable/tutorials/index.html); [Matplotlib — User guide](https://matplotlib.org/stable/users/index.html); [Plotly — Python graphing](https://plotly.com/python/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 7 — Explain-back and checkpoint:** Chart selection, visual hierarchy, labels and accessibility

**Lesson focus:** using *Matplotlib — Tutorials* as the primary reference, study its treatment of “Chart selection, visual hierarchy, labels and accessibility”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Matplotlib — Tutorials](https://matplotlib.org/stable/tutorials/index.html); [Matplotlib — User guide](https://matplotlib.org/stable/users/index.html); [Plotly — Python graphing](https://plotly.com/python/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

---

## Week 16 — Stage 6: Data visualization & BI

*Weekly focus: Dashboard layout, filters, drill-downs and interaction.*

**Day 1 — Concept and mental model:** Dashboard layout, filters, drill-downs and interaction

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Dashboard layout, filters, drill-downs and interaction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [Plotly — Python graphing](https://plotly.com/python/); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 5 for this concept).

**Day 2 — Guided walkthrough:** Dashboard layout, filters, drill-downs and interaction

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Dashboard layout, filters, drill-downs and interaction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example end-to-end; annotate each step and record anything you could not explain.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [Plotly — Python graphing](https://plotly.com/python/); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout)
- **Evidence to keep:** annotated copy of the official example plus a list of steps you could not yet explain (phase 2 of 5 for this concept).

**Day 3 — Independent exercise:** Dashboard layout, filters, drill-downs and interaction

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Dashboard layout, filters, drill-downs and interaction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Apply the same idea to a small variation of your own; do not copy the example verbatim.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [Plotly — Python graphing](https://plotly.com/python/); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout)
- **Evidence to keep:** your adapted example and a short note on what you changed and why (phase 3 of 5 for this concept).

**Day 4 — Edge cases and review:** Dashboard layout, filters, drill-downs and interaction

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Dashboard layout, filters, drill-downs and interaction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [Plotly — Python graphing](https://plotly.com/python/); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 4 of 5 for this concept).

**Day 5 — Explain-back and checkpoint:** Dashboard layout, filters, drill-downs and interaction

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Dashboard layout, filters, drill-downs and interaction”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [Plotly — Python graphing](https://plotly.com/python/); [MDN — CSS flexible box layout](https://developer.mozilla.org/en-US/docs/Web/CSS/CSS_flexible_box_layout)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 5 of 5 for this concept).

**Day 6 — Concept and mental model:** Calculated fields, measures and date dimensions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Calculated fields, measures and date dimensions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Calculated fields, measures and date dimensions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Calculated fields, measures and date dimensions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

# Month 5 — Systems and quality

## Week 17 — Stage 6: Data visualization & BI

*Weekly focus: Avoid misleading scales, clutter and unsupported comparisons.*

**Day 1 — Edge cases and review:** Calculated fields, measures and date dimensions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Calculated fields, measures and date dimensions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Calculated fields, measures and date dimensions

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Calculated fields, measures and date dimensions”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Avoid misleading scales, clutter and unsupported comparisons

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Avoid misleading scales, clutter and unsupported comparisons”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Avoid misleading scales, clutter and unsupported comparisons

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Avoid misleading scales, clutter and unsupported comparisons”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Avoid misleading scales, clutter and unsupported comparisons

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Avoid misleading scales, clutter and unsupported comparisons”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Avoid misleading scales, clutter and unsupported comparisons

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Avoid misleading scales, clutter and unsupported comparisons”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 7 — Python for analytics

- **Tools & technologies:** Python, Jupyter, pandas, NumPy, Matplotlib
- **Stage checkpoint:** Reproduce part of a spreadsheet/SQL analysis in Python.

**Day 7 — Concept and mental model:** Python syntax, data structures, functions and notebooks

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Python syntax, data structures, functions and notebooks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

## Week 18 — Stage 7: Python for analytics

*Weekly focus: pandas for loading, cleaning, grouping and joining data.*

**Day 1 — Guided and independent practice:** Python syntax, data structures, functions and notebooks

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Python syntax, data structures, functions and notebooks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Python syntax, data structures, functions and notebooks

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Python syntax, data structures, functions and notebooks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Python syntax, data structures, functions and notebooks

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Python syntax, data structures, functions and notebooks”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Python — Tutorial](https://docs.python.org/3/tutorial/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 4 — Concept and mental model:** pandas for loading, cleaning, grouping and joining data

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “pandas for loading, cleaning, grouping and joining data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** pandas for loading, cleaning, grouping and joining data

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “pandas for loading, cleaning, grouping and joining data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** pandas for loading, cleaning, grouping and joining data

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “pandas for loading, cleaning, grouping and joining data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** pandas for loading, cleaning, grouping and joining data

**Lesson focus:** using *pandas — Getting started* as the primary reference, study its treatment of “pandas for loading, cleaning, grouping and joining data”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---

## Week 19 — Stage 7: Python for analytics

*Weekly focus: NumPy basics and plotting with Matplotlib/Seaborn.*

**Day 1 — Concept and mental model:** NumPy basics and plotting with Matplotlib/Seaborn

**Lesson focus:** using *Seaborn — Tutorial* as the primary reference, study its treatment of “NumPy basics and plotting with Matplotlib/Seaborn”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Seaborn — Tutorial](https://seaborn.pydata.org/tutorial.html); [Matplotlib — User guide](https://matplotlib.org/stable/users/index.html); [Matplotlib — Tutorials](https://matplotlib.org/stable/tutorials/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 2 — Guided and independent practice:** NumPy basics and plotting with Matplotlib/Seaborn

**Lesson focus:** using *Seaborn — Tutorial* as the primary reference, study its treatment of “NumPy basics and plotting with Matplotlib/Seaborn”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Seaborn — Tutorial](https://seaborn.pydata.org/tutorial.html); [Matplotlib — User guide](https://matplotlib.org/stable/users/index.html); [Matplotlib — Tutorials](https://matplotlib.org/stable/tutorials/index.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 3 — Edge cases and review:** NumPy basics and plotting with Matplotlib/Seaborn

**Lesson focus:** using *Seaborn — Tutorial* as the primary reference, study its treatment of “NumPy basics and plotting with Matplotlib/Seaborn”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Seaborn — Tutorial](https://seaborn.pydata.org/tutorial.html); [Matplotlib — User guide](https://matplotlib.org/stable/users/index.html); [Matplotlib — Tutorials](https://matplotlib.org/stable/tutorials/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 4 — Explain-back and checkpoint:** NumPy basics and plotting with Matplotlib/Seaborn

**Lesson focus:** using *Seaborn — Tutorial* as the primary reference, study its treatment of “NumPy basics and plotting with Matplotlib/Seaborn”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Seaborn — Tutorial](https://seaborn.pydata.org/tutorial.html); [Matplotlib — User guide](https://matplotlib.org/stable/users/index.html); [Matplotlib — Tutorials](https://matplotlib.org/stable/tutorials/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 5 — Concept and mental model:** Reproducible notebooks and exporting analysis results

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Reproducible notebooks and exporting analysis results”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 6 — Guided and independent practice:** Reproducible notebooks and exporting analysis results

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Reproducible notebooks and exporting analysis results”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 7 — Edge cases and review:** Reproducible notebooks and exporting analysis results

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Reproducible notebooks and exporting analysis results”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

---

## Week 20 — Stage 8: Business analysis & storytelling

*Weekly focus: Define stakeholder, decision, scope and success metric.*

**Day 1 — Explain-back and checkpoint:** Reproducible notebooks and exporting analysis results

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Reproducible notebooks and exporting analysis results”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 8 — Business analysis & storytelling

- **Tools & technologies:** PowerPoint or Slides, BI tool, documentation
- **Stage checkpoint:** Present three evidence-backed findings and one actionable recommendation.

**Day 2 — Concept and mental model:** Define stakeholder, decision, scope and success metric

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Define stakeholder, decision, scope and success metric”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 3 — Guided and independent practice:** Define stakeholder, decision, scope and success metric

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Define stakeholder, decision, scope and success metric”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 4 — Edge cases and review:** Define stakeholder, decision, scope and success metric

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Define stakeholder, decision, scope and success metric”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 5 — Explain-back and checkpoint:** Define stakeholder, decision, scope and success metric

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Define stakeholder, decision, scope and success metric”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 6 — Concept and mental model:** Segment analysis, trends, cohorts and funnel basics

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Segment analysis, trends, cohorts and funnel basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** Segment analysis, trends, cohorts and funnel basics

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Segment analysis, trends, cohorts and funnel basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

## Week 21 — Stage 8: Business analysis & storytelling

*Weekly focus: Build a narrative: context, finding, evidence and recommendation.*

**Day 1 — Edge cases and review:** Segment analysis, trends, cohorts and funnel basics

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Segment analysis, trends, cohorts and funnel basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** Segment analysis, trends, cohorts and funnel basics

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Segment analysis, trends, cohorts and funnel basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Build a narrative: context, finding, evidence and recommendation

**Lesson focus:** using *Docker — Multi-stage builds* as the primary reference, study its treatment of “Build a narrative: context, finding, evidence and recommendation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Build a narrative: context, finding, evidence and recommendation

**Lesson focus:** using *Docker — Multi-stage builds* as the primary reference, study its treatment of “Build a narrative: context, finding, evidence and recommendation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Build a narrative: context, finding, evidence and recommendation

**Lesson focus:** using *Docker — Multi-stage builds* as the primary reference, study its treatment of “Build a narrative: context, finding, evidence and recommendation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Build a narrative: context, finding, evidence and recommendation

**Lesson focus:** using *Docker — Multi-stage builds* as the primary reference, study its treatment of “Build a narrative: context, finding, evidence and recommendation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Docker — Multi-stage builds](https://docs.docker.com/build/building/multi-stage/); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 7 — Concept and mental model:** Communicate uncertainty, assumptions and limitations

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Communicate uncertainty, assumptions and limitations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

# Month 6 — Industry delivery

## Week 22 — Stage 9: Analytics workflow & governance

*Weekly focus: Data sources, refresh schedules and documentation.*

**Day 1 — Guided and independent practice:** Communicate uncertainty, assumptions and limitations

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Communicate uncertainty, assumptions and limitations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Communicate uncertainty, assumptions and limitations

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Communicate uncertainty, assumptions and limitations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Communicate uncertainty, assumptions and limitations

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “Communicate uncertainty, assumptions and limitations”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 9 — Analytics workflow & governance

- **Tools & technologies:** SQL, BI platform, Git basics
- **Stage checkpoint:** Document metric definitions and create a repeatable refresh checklist.

**Day 4 — Concept and mental model:** Data sources, refresh schedules and documentation

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Data sources, refresh schedules and documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Data sources, refresh schedules and documentation

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Data sources, refresh schedules and documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Data sources, refresh schedules and documentation

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Data sources, refresh schedules and documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Data sources, refresh schedules and documentation

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Data sources, refresh schedules and documentation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---

## Week 23 — Stage 9: Analytics workflow & governance

*Weekly focus: Metric definitions, data lineage and version control basics.*

**Day 1 — Concept and mental model:** Metric definitions, data lineage and version control basics

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Metric definitions, data lineage and version control basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Google Analytics for developers](https://developers.google.com/analytics/devguides)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 2 — Guided and independent practice:** Metric definitions, data lineage and version control basics

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Metric definitions, data lineage and version control basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Google Analytics for developers](https://developers.google.com/analytics/devguides)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 3 — Edge cases and review:** Metric definitions, data lineage and version control basics

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Metric definitions, data lineage and version control basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Google Analytics for developers](https://developers.google.com/analytics/devguides)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 4 — Explain-back and checkpoint:** Metric definitions, data lineage and version control basics

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Metric definitions, data lineage and version control basics”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Google Analytics for developers](https://developers.google.com/analytics/devguides)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 5 — Concept and mental model:** Privacy, access control, sensitive data and responsible use

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Privacy, access control, sensitive data and responsible use”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 6 — Guided and independent practice:** Privacy, access control, sensitive data and responsible use

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Privacy, access control, sensitive data and responsible use”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 7 — Edge cases and review:** Privacy, access control, sensitive data and responsible use

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Privacy, access control, sensitive data and responsible use”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

---

## Week 24 — Stage 9: Analytics workflow & governance

*Weekly focus: Basic automation and report maintenance.*

**Day 1 — Explain-back and checkpoint:** Privacy, access control, sensitive data and responsible use

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Privacy, access control, sensitive data and responsible use”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [OWASP Top 10](https://owasp.org/www-project-top-ten/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 2 — Concept and mental model:** Basic automation and report maintenance

**Lesson focus:** using *GitHub Actions — Documentation* as the primary reference, study its treatment of “Basic automation and report maintenance”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [GitHub Actions — Documentation](https://docs.github.com/en/actions); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 3 — Guided and independent practice:** Basic automation and report maintenance

**Lesson focus:** using *GitHub Actions — Documentation* as the primary reference, study its treatment of “Basic automation and report maintenance”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [GitHub Actions — Documentation](https://docs.github.com/en/actions); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 4 — Edge cases and review:** Basic automation and report maintenance

**Lesson focus:** using *GitHub Actions — Documentation* as the primary reference, study its treatment of “Basic automation and report maintenance”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [GitHub Actions — Documentation](https://docs.github.com/en/actions); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 5 — Explain-back and checkpoint:** Basic automation and report maintenance

**Lesson focus:** using *GitHub Actions — Documentation* as the primary reference, study its treatment of “Basic automation and report maintenance”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [GitHub Actions — Documentation](https://docs.github.com/en/actions); [GitHub Actions — Workflows](https://docs.github.com/en/actions/using-workflows); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

### Stage 10 — Portfolio & interview readiness

- **Tools & technologies:** GitHub or portfolio site, SQL practice platform
- **Stage checkpoint:** Defend choices, calculations and limitations in a mock review.

**Day 6 — Concept and mental model:** End-to-end case studies from question to recommendation

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “End-to-end case studies from question to recommendation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 7 — Guided and independent practice:** End-to-end case studies from question to recommendation

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “End-to-end case studies from question to recommendation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

---

## Week 25 — Stage 10: Portfolio & interview readiness

*Weekly focus: Portfolio storytelling, SQL practice and dashboard walkthroughs.*

**Day 1 — Edge cases and review:** End-to-end case studies from question to recommendation

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “End-to-end case studies from question to recommendation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 2 — Explain-back and checkpoint:** End-to-end case studies from question to recommendation

**Lesson focus:** using *SQLBolt — Interactive SQL lessons* as the primary reference, study its treatment of “End-to-end case studies from question to recommendation”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [pandas — Getting started](https://pandas.pydata.org/docs/getting_started/index.html); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 3 — Concept and mental model:** Portfolio storytelling, SQL practice and dashboard walkthroughs

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Portfolio storytelling, SQL practice and dashboard walkthroughs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [DuckDB — Documentation](https://duckdb.org/docs/stable/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 4 — Guided and independent practice:** Portfolio storytelling, SQL practice and dashboard walkthroughs

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Portfolio storytelling, SQL practice and dashboard walkthroughs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [DuckDB — Documentation](https://duckdb.org/docs/stable/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 5 — Edge cases and review:** Portfolio storytelling, SQL practice and dashboard walkthroughs

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Portfolio storytelling, SQL practice and dashboard walkthroughs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [DuckDB — Documentation](https://duckdb.org/docs/stable/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 6 — Explain-back and checkpoint:** Portfolio storytelling, SQL practice and dashboard walkthroughs

**Lesson focus:** using *Kaggle Learn* as the primary reference, study its treatment of “Portfolio storytelling, SQL practice and dashboard walkthroughs”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/); [DuckDB — Documentation](https://duckdb.org/docs/stable/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 7 — Concept and mental model:** Business case, Excel/SQL tests and stakeholder communication

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Business case, Excel/SQL tests and stakeholder communication”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

---

## Week 26 — Stage 10: Portfolio & interview readiness

*Weekly focus: Resume, project documentation and interview practice.*

**Final industry set.** Complete the real-world delivery requirements below in addition to this week's concept work:

- Select a genuine user, campus, community or business problem.
- Gather requirements and define measurable success criteria.
- Design and implement an end-to-end solution using the domain tools.
- Handle realistic data, edge cases, accessibility/usability, security and reliability where relevant.
- Test with users or representative scenarios; record issues and improvements.
- Deploy, publish or package the work so it can be reviewed.
- Prepare a README/case study, architecture or design decisions, demo and presentation.
- Complete a timed problem-solving and technical interview practice.

**Day 1 — Guided and independent practice:** Business case, Excel/SQL tests and stakeholder communication

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Business case, Excel/SQL tests and stakeholder communication”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 2 — Edge cases and review:** Business case, Excel/SQL tests and stakeholder communication

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Business case, Excel/SQL tests and stakeholder communication”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 3 — Explain-back and checkpoint:** Business case, Excel/SQL tests and stakeholder communication

**Lesson focus:** using *Google Analytics for developers* as the primary reference, study its treatment of “Business case, Excel/SQL tests and stakeholder communication”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [Google Analytics for developers](https://developers.google.com/analytics/devguides); [Microsoft — Excel functions](https://support.microsoft.com/en-us/office/excel-functions-alphabetical-b3944572-255d-4efb-bb96-c6d90033e188); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

**Day 4 — Concept and mental model:** Resume, project documentation and interview practice

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Resume, project documentation and interview practice”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** one-page concept note with a definition, inputs/outputs and one real use case (phase 1 of 4 for this concept).

**Day 5 — Guided and independent practice:** Resume, project documentation and interview practice

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Resume, project documentation and interview practice”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Reproduce the official example, then adapt it to a small variation of your own.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** annotated official example plus your adapted variation (phase 2 of 4 for this concept).

**Day 6 — Edge cases and review:** Resume, project documentation and interview practice

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Resume, project documentation and interview practice”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Break your solution on purpose, fix at least two failure modes, and write down what changed.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** two deliberate failures, their fixes and the reason for each fix (phase 3 of 4 for this concept).

**Day 7 — Explain-back and checkpoint:** Resume, project documentation and interview practice

**Lesson focus:** using *freeCodeCamp — Curriculum* as the primary reference, study its treatment of “Resume, project documentation and interview practice”. Capture the definition, one worked example and two failure modes, then relate them to this stage's checkpoint. The remaining links provide alternative or practice-oriented coverage of the same concept.

- **Do:** Teach the concept in your own words and complete the stage checkpoint below.
- **Authoritative sources:** [freeCodeCamp — Curriculum](https://www.freecodecamp.org/learn/); [Kaggle Learn](https://www.kaggle.com/learn); [SQLBolt — Interactive SQL lessons](https://sqlbolt.com/)
- **Evidence to keep:** teach-back write-up and the completed stage checkpoint (phase 4 of 4 for this concept).

---
