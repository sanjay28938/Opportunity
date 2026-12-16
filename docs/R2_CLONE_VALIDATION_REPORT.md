# R2 Clone Validation Report — Quick Check Repair (2026-12-13)

**Result: R2 INVESTIGATION + CLONE VALIDATION COMPLETE — 2,174 Quick Checks generated and verified on an isolated clone only. Live Main was NOT modified. No R3+ work begun. STOP pending separate live-write approval.**

## 1. Baseline captured (read-only)

- Live DB `backend/opportunity.db` SHA-256 at start and end: `4729856e725b15a4ac896a15cdf35fa47e26b68dd44aceb252809e863bebf6db` — identical to the R1-live final hash in `R1_LIVE_COMPLETION_REPORT.md` §13. Integrity `ok` throughout.
- Clone created via SQLite backup API from a read-only live connection: `backend/.runtime/r2_clone.db` (pre-write SHA `f805a328…25e422d`; post-validation SHA `46a3a5bc17ae7c620f04dfb74613decf6b6ace50d6fbd63b3200bd7cbefe312b`). All R2 writes were applied only to this clone. Generator additionally refuses any `--db` path not containing `clone`.
- Schemas/services inspected: `quick_check_questions(id, concept_id FK→concepts.id ON DELETE CASCADE, question, options JSON, correct_option_index, explanation, order_index)` — **no difficulty column exists on Quick Checks** (difficulty is inherited from the parent concept); serving path `GET /curriculum/days/{week}/{day}?domain_id=` returns per-concept `quick_checks`.

## 2. Exact affected count and IDs (independently reconciled on live)

**2,179 published concepts have zero Quick Checks** = 1,997 on domains 1–10 (R2 scope) + 182 on domain 11 (AI Engineer alias, **excluded per instruction**).

| Domain | Zero-QC published | Roadmap | Authored | Clone QCs created |
|---|---|---|---|---|
| 1 Java | 209 | 182 | 27 | 236 |
| 2 Python | 218 | 182 | 36 | 254 |
| 3 Full Stack | 215 | 182 | 33 | 248 |
| 4 Data Analyst | 221 | 182 | 39 | 260 |
| 5 FDE | 224 | 182 | 42 | 266 |
| 6 Backend | 182 | 182 | 0 | 182 |
| 7 Data Scientist | 182 | 182 | 0 | 182 |
| 8 AI/ML Engineer | 182 | 182 | 0 | 182 |
| 9 Data Engineer | 182 | 182 | 0 | 182 |
| 10 UI/UX Designer | 182 | 182 | 0 | 182 |
| 11 AI Engineer (alias, excluded) | 182 | 182 | 0 | **0 — excluded** |
| **Total** | **2,179** | **2,002** | **177** | **2,174 rows for 1,997 concepts** |

Difficulty of affected D1–10 concepts: basic 352 · intermediate 923 · advanced 722 (each roadmap domain set: 28/84/70). Full record-by-record list with domain/week/day/type/difficulty/title/disposition: **`docs/R2_AFFECTED_CONCEPTS.csv`** (2,179 rows + header; SHA-256 `a49df7dc7797abc34303464b35ab38c83ae489c202780a8b3d4fca44b4b0646e`). The 177 authored IDs are also listed in Appendix A.

## 3. Generation procedure (clone) and Quick Checks created per domain

Script: `backend/.runtime/r2_generate_qc.py` (dry-run validated, then clone apply). Three deterministic, lesson-grounded patterns — every correct option, explanation and distractor is taken **verbatim from this platform's own lesson `content_blocks`**; no external text is introduced:

- **A1 misconception** (authored, 177): stem quotes the lesson's documented `common_mistakes` misconception; correct = that item's `truth`; explanation = `truth` + lesson `correction`; distractors = truths of other same-domain concepts.
- **A2 core principle** (authored, 177): correct = one of the lesson's `key_principles` (deterministic pick); distractors = key principles of other same-domain concepts; explanation cites the lesson summary/key principle.
- **R1 stage checkpoint** (roadmap, 1,820): correct = the lesson's stage-checkpoint objective (`key_principles[0]`, prefix stripped); stem names the lesson title and today's phase (`key_principles[1]`); distractors = stage checkpoints of other roadmap topics in the same domain; exclusion of phase-instruction texts from the distractor pool was caught in dry-run and fixed before applying.

Coverage: **1,997/1,997 in-scope concepts now have ≥1 Quick Check on the clone** (177 authored ×2, 1,820 roadmap ×1); zero-QC published on clone = 0 for D1–10 (D11 alias remains 182 by design). Clone QC total 8,842 → **11,016** (new row ids 12461–14634). Per-domain created counts in §2 table.

## 4. Question-quality validation

- **Structure (all 2,174 new rows):** exactly 4 options, 4 distinct (case-insensitive), `correct_option_index ∈ 0..3`, non-empty question and explanation; explanation length min 101 chars (avg 173). Correct-position distribution balanced: 0:574 · 1:512 · 2:536 · 3:552.
- **Answer-key correctness by construction + verified:** 2,174/2,174 correct options are verbatim items parsed from the target concept's own lesson blocks (truth / key principle / stage checkpoint) — machine-verified against `content_blocks`, 0 ungrounded. Distractors filtered by word-Jaccard < 0.40 vs the correct option and same-domain pooling, so no near-duplicate or second-correct options by construction.
- **Level match:** questions attach to concepts at their existing difficulty (basic/intermediate/advanced per §2); stems use recall/application phrasing appropriate to beginner-track lessons.
- **Sample audit:** 26-row sample (seeded random 10 authored + 10 roadmap, plus forced D5 `fde_v2_*`, D9 and D10 roadmap representatives) inspected item-by-item in `backend/.runtime/r2_sample_audit.txt`. Authored A1 items are strong (real misconception → lesson truth + correction). A2 items are unambiguous but occasionally easy-heuristics (a distractor from a different sub-topic can be obviously unrelated). Roadmap R1 items assess objective-matching (§7 risk), not deep recall.

## 5. Duplicate detection

- New rows: **0** normalized-stem duplicates within the new set; **0** collisions with any of the 8,842 pre-existing live stems (normalized).
- Semantic repetition (disclosed, §7): roadmap topics repeat over 5 consecutive days sharing one title/stage-checkpoint — 397 (title, correct-option) groups of size ≤5 receive the same correct text; stems differ only by the phase clause.
- Pre-existing (not introduced or fixed by R2): live bank already contains 1,123 normalized duplicate-stem groups and 2 duplicate-option rows (QC ids 360 `py_w1d3_conditionals_flow`, 377 `py_w1d7_weekly_recap`) — untouched, flagged in §7.

## 6. Copyright and source checks

- All question text is assembled from **this platform's own original lesson content** (`concepts.content_blocks` in the Main DB) using original template stems written for R2. No third-party website/course/book question text was copied; no external source was fetched for question content; no new URLs were added. Roadmap lessons' linked official documentation remains link-only (per `RESOURCE_REGISTRY.csv`/licensing report) and nothing from those sources is reproduced. Registry (`docs/RESOURCE_REGISTRY.csv`, 335 rows) was read as required; R2 creates no registry entries because no external resource is introduced. **Copyright posture: compliant — original, internally-sourced items only.**

## 7. Remaining gaps and risks

1. **Roadmap R1 cognitive level (main quality risk):** R1 items test matching a lesson title to its stage checkpoint. Correct, unambiguous, objective-aligned — but low-order. The 5-day topic repetition (397 groups) means a student can recognise the repeated correct option across days. Mitigation options for the approval gate: accept as interim coverage (replaces "No Quick Checks configured" dead-ends), or commission richer per-day items from the lessons' `takeaway`/`tools` content before live.
2. **A2 distractor plausibility variance:** same-domain pooling occasionally yields an obviously-irrelevant distractor (sampled; unambiguous but easy). No incorrect-key risk found.
3. **Pre-existing bank defects (out of R2 scope):** 2 duplicate-option QC rows and 1,123 pre-existing duplicate-stem groups in the live bank (§5) remain; recommend a separate bank-cleanup batch.
4. **D11 alias (182)** remains zero-QC by instruction (alias-domain decision belongs to R7).
5. **Unpublished concepts** (draft/reviewed/archived) were out of scope — only published concepts were reconciled.
6. Correctness is verbatim-grounded but **not human-editorially reviewed** item-by-item (26-row sample only); a pre-live editorial spot-check of the R1 pattern is recommended.

## 8. Tests, API and browser results (clone)

- **Regression tests** (live test DB, post-generation): `test_domain_alignment_repair + test_hints + test_code_trace_and_authentic_curriculum + test_curriculum_engine_phase1` → **34 passed**; live SHA unchanged after the run.
- **Clone API** (`:8012` on `r2_clone.db`, login 200 as existing verification student): D6 w1d1, D5 w1d1 (`fde_v2_*` ×2 each), D1 w1d6 (`java_v2_w1d6_arraylist` ×2), D2 w1d4 (`py_v2_w1d4_lists` ×2), D9 w1d1, D10 w1d1, D3 w3d1 — served `quick_checks` match clone DB for every published concept (held `d3_w3d1_c1` correctly absent from published payload).
- **Browser** (clone frontend dev `:3002` → clone backend `:8012`, existing D6 student, no new live records): D6 Week 1 Day 1 roadmap lesson "Choose one primary language…" modal now renders **Q1** with the 4 generated options and correct checkpoint (screenshot `backend/.runtime/r2_screenshots/d6_w1d1_roadmap_lesson_qc_question.jpeg`; modal-top view `…_qc_top.jpeg`); "No Quick Checks configured" absent — the exact dead-end seen on live roadmap lessons during R4. Clone services stopped afterwards; Main `:8000`, frontend `:3000`, Pilot `:8001` healthy.

## 9. Preservation / before-after comparison

- Clone vs live after all validation (including API + browser use): **every table except `quick_check_questions` is row-identical**; integrity `ok` on both; FK violations = the same 6 pre-existing `task_hints` orphans on both. Student counts identical (users 124, plans 24, test_answers 453, student_day_progress 13). No student answers/attempts, diagnostics, hints, or curriculum structure were modified; no D11 records touched.
- Live hash before = after = `4729856e…6db`; Pilot untouched; Git state preserved (no commit/reset/clean/push).

## 10. Exact proposed live-write scope (for separate approval — NOT executed)

1. Stop only Main `:8000`; take a fresh verified SQLite-backup-API backup (abort if its hash/counts differ); abort-guard live SHA == `4729856e725b15a4ac896a15cdf35fa47e26b68dd44aceb252809e863bebf6db`.
2. **INSERT exactly 2,174 rows** into `quick_check_questions` generated by the clone-validated procedure for the 1,997 D1–10 concepts in `docs/R2_AFFECTED_CONCEPTS.csv` (`INCLUDE_D1_10`): 177 authored × (A1 order 1 + A2 order 2) + 1,820 roadmap × (R1 order 1). Zero updates/deletes; no other table or column changed; D11 (182) excluded.
3. Verify: live QC 8,842 → 11,016; zero-QC published D1–10 = 0; structural/duplicate checks re-run; integrity `ok`; FK still only the 6 known orphans; all non-QC tables row-identical to backup; 34 regression tests; API + browser spot-checks (D1/D5/D6 + a roadmap lesson); restart Main; record final SHA.
4. Decision needed at the gate: accept R1 roadmap pattern as-is, or first strengthen per-day roadmap items (§7.1).

**STOP — awaiting separate approval. Live Main has not been written.**

## Appendix A — Authored in-scope concept IDs (177)

- **D1 (27):** java_v2_w1d6_arraylist, java_v2_w1d6_generics, java_v2_w1d6_iterators, java_v2_w1d7_ledger_model, java_v2_w1d7_ledger_engine, java_v2_w1d7_cli_audit, java_v2_w2d1_classes_objects, java_v2_w2d1_constructors_this, java_v2_w2d1_heap_references, java_v2_w2d2_access_modifiers, java_v2_w2d2_getters_setters, java_v2_w2d2_package_namespaces, java_v2_w2d3_extends_super, java_v2_w2d3_override_annotation, java_v2_w2d3_polymorphic_dispatch, java_v2_w2d4_abstract_classes, java_v2_w2d4_interfaces_contracts, java_v2_w2d4_multiple_interfaces, java_v2_w2d5_hashmap_internals, java_v2_w2d5_hashcode_equals, java_v2_w2d5_hashset_dedup, java_v2_w2d6_checked_unchecked, java_v2_w2d6_try_catch_finally, java_v2_w2d6_custom_exceptions, java_v2_w2d7_bank_domain_models, java_v2_w2d7_polymorphic_accounts, java_v2_w2d7_capstone_payment_engine
- **D2 (36):** py_v2_w1d2_while_loops, py_w1d3_functions_def, py_v2_w1d3_scope_params, py_v2_w1d4_lists, py_v2_w1d4_tuples, py_v2_w1d4_memory_mutation, py_v2_w1d5_dicts, py_v2_w1d5_sets, py_v2_w1d5_hash_table_mechanics, py_v2_w1d6_comprehensions, py_v2_w1d6_generators, py_v2_w1d6_itertools, py_v2_w1d7_project_architecture, py_v2_w1d7_gradebook_implementation, py_v2_w1d7_defense_review, py_v2_w2d1_exceptions, py_v2_w2d1_custom_exceptions, py_v2_w2d1_defensive_design, py_v2_w2d2_file_streams, py_v2_w2d2_context_managers_with, py_v2_w2d2_json_csv_serialization, py_v2_w2d3_modules_import_system, py_v2_w2d3_packages_init_py, py_v2_w2d3_virtual_environments_pip, py_v2_w2d4_classes_instances, py_v2_w2d4_init_self_mechanics, py_v2_w2d4_instance_class_static_methods, py_v2_w2d5_encapsulation_properties, py_v2_w2d5_composition_vs_inheritance, py_v2_w2d5_dunder_protocols, py_v2_w2d6_http_requests, py_v2_w2d6_rest_json, py_v2_w2d6_api_resilience, py_v2_w2d7_finance_model, py_v2_w2d7_cli_engine, py_v2_w2d7_capstone_report
- **D3 (33):** fs_v2_w1d4_js_engine, fs_v2_w1d4_types_coercion, fs_v2_w1d4_functions_scope, fs_v2_w1d5_dom_tree, fs_v2_w1d5_element_selection, fs_v2_w1d5_dynamic_dom_mutation, fs_v2_w1d6_event_delegation, fs_v2_w1d6_event_loop_bubbling, fs_v2_w1d6_form_validation, fs_v2_w1d7_spa_state, fs_v2_w1d7_component_rendering, fs_v2_w1d7_project_audit, fs_v2_w2d1_event_loop_microtasks, fs_v2_w2d1_promises_states, fs_v2_w2d1_async_await_flow, fs_v2_w2d2_fetch_api, fs_v2_w2d2_rest_json_parsing, fs_v2_w2d2_api_error_handling, fs_v2_w2d3_backend_architecture, fs_v2_w2d3_api_routing_middleware, fs_v2_w2d3_request_response_lifecycle, fs_v2_w2d4_sql_crud, fs_v2_w2d4_relational_schema, fs_v2_w2d4_table_joins, fs_v2_w2d5_db_drivers, fs_v2_w2d5_parameterized_queries, fs_v2_w2d5_connection_pooling, fs_v2_w2d6_cors_preflight, fs_v2_w2d6_fullstack_data_flow, fs_v2_w2d6_jwt_auth_headers, fs_v2_w2d7_crud_fullstack_model, fs_v2_w2d7_api_integration, fs_v2_w2d7_capstone_deployment
- **D4 (39):** da_v2_w1d2_cell_referencing, da_v2_w1d2_logical_functions, da_v2_w1d2_nested_logic, da_v2_w1d3_xlookup_index_match, da_v2_w1d3_text_cleaning, da_v2_w1d3_data_reconciliation, da_v2_w1d4_tables_keys, da_v2_w1d4_sql_select_filter, da_v2_w1d4_data_types_nulls, da_v2_w1d5_aggregate_functions, da_v2_w1d5_group_by_mechanics, da_v2_w1d5_having_vs_where, da_v2_w1d6_inner_join, da_v2_w1d6_left_join_nulls, da_v2_w1d6_reconciliation_audit, da_v2_w1d7_audit_schema, da_v2_w1d7_sales_kpis, da_v2_w1d7_reconciliation_report, da_v2_w2d1_jupyter_numpy, da_v2_w2d1_vectorized_operations, da_v2_w2d1_array_indexing, da_v2_w2d2_series_dataframe, da_v2_w2d2_csv_loading_inspection, da_v2_w2d2_loc_iloc_selection, da_v2_w2d3_boolean_filtering, da_v2_w2d3_missing_data_imputation, da_v2_w2d3_pandas_groupby_agg, da_v2_w2d4_descriptive_stats, da_v2_w2d4_outlier_detection_iqr, da_v2_w2d4_correlation_analysis, da_v2_w2d5_visualization_grammar, da_v2_w2d5_matplotlib_figures, da_v2_w2d5_seaborn_statistical_charts, da_v2_w2d6_powerbi_interface_star_schema, da_v2_w2d6_dax_measures, da_v2_w2d6_executive_storytelling, da_v2_w2d7_churn_data_prep, da_v2_w2d7_diagnostic_cross_tab, da_v2_w2d7_executive_retention_report
- **D5 (42):** fde_v2_w1d1_role, fde_v2_w1d1_architecture, fde_v2_w1d1_stakeholders, fde_v2_w1d2_http_protocols, fde_v2_w1d2_rest_contracts, fde_v2_w1d2_auth_headers, fde_v2_w1d3_stream_ingestion, fde_v2_w1d3_json_lines, fde_v2_w1d3_chunked_processing, fde_v2_w1d4_pydantic_contracts, fde_v2_w1d4_data_validation, fde_v2_w1d4_normalization_rules, fde_v2_w1d5_deterministic_matching, fde_v2_w1d5_fuzzy_matching, fde_v2_w1d5_deduplication_pipeline, fde_v2_w1d6_sql_schema, fde_v2_w1d6_atomic_transactions, fde_v2_w1d6_upsert_merge, fde_v2_w1d7_pipeline_architecture, fde_v2_w1d7_pipeline_implementation, fde_v2_w1d7_pipeline_audit, fde_v2_w2d1_timeouts_deadlines, fde_v2_w2d1_exponential_backoff_jitter, fde_v2_w2d1_circuit_breakers, fde_v2_w2d2_event_driven_architecture, fde_v2_w2d2_webhook_receivers, fde_v2_w2d2_hmac_signatures, fde_v2_w2d3_task_queues, fde_v2_w2d3_worker_architecture, fde_v2_w2d3_dead_letter_queues, fde_v2_w2d4_polyglot_persistence, fde_v2_w2d4_cache_invalidation_invariants, fde_v2_w2d4_eventual_consistency, fde_v2_w2d5_docker_containers, fde_v2_w2d5_dockerfile_multi_stage, fde_v2_w2d5_environment_parity, fde_v2_w2d6_structured_json_logging, fde_v2_w2d6_health_probes_readiness, fde_v2_w2d6_metrics_slas, fde_v2_w2d7_sync_agent_model, fde_v2_w2d7_fault_tolerant_pipeline, fde_v2_w2d7_capstone_audit_observability
- **D6–D10 authored:** none (all zero-QC authored concepts are in D1–D5). Roadmap IDs follow `roadmap_<domain>_w{week}d{day}` for all 182 days × 10 domains — enumerated record-by-record in `docs/R2_AFFECTED_CONCEPTS.csv`.
