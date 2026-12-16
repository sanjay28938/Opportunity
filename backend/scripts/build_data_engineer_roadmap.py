"""Build the missing ``data_engineer`` roadmap spec (182 days) and merge it
into ``app/curriculum/data/roadmap_curriculum.json``.

Data Engineer was the only one of the 11 DB domains with NO entry in the
roadmap specification, so ``seed_roadmap_topics.py`` never created genuine
roadmap concepts for it (domain 9 had only generic coming_soon concepts).

The spec follows the exact schema of the other 10 domains: 10 stages x
4 concepts, 182 day records cycling the standard 5 phase labels, weeks
derived from day order. Idempotent: refuses to overwrite an existing
``data_engineer`` entry unless --force is passed.
"""
from __future__ import annotations

import argparse
import json
from pathlib import Path

SPEC_PATH = Path(__file__).resolve().parent.parent / "app" / "curriculum" / "data" / "roadmap_curriculum.json"

PHASE_CYCLE = [
    ("Concept and mental model", "Read the primary source; write a one-page note defining the concept, its inputs, outputs and why it exists."),
    ("Guided walkthrough", "Reproduce the official example end-to-end; annotate each step and record anything you could not explain."),
    ("Independent exercise", "Apply the same idea to a small variation of your own; do not copy the example verbatim."),
    ("Edge cases and review", "Break your solution on purpose, fix at least two failure modes, and write down what changed."),
    ("Explain-back and checkpoint", "Teach the concept in your own words and complete the stage checkpoint below."),
]

# stage_no -> (stage_title, sources, [(topic, tools, checkpoint) x4])
STAGES = {
    1: (
        "Relational data & advanced SQL foundations",
        [
            {"title": "PostgreSQL — Tutorial", "url": "https://www.postgresql.org/docs/current/tutorial.html"},
            {"title": "PostgreSQL — Window Functions", "url": "https://www.postgresql.org/docs/current/tutorial-window.html"},
            {"title": "Mode — SQL Tutorial", "url": "https://mode.com/sql-tutorial"},
        ],
        [
            ("Relational modeling, normalization, keys and constraints for pipeline tables", "PostgreSQL or MySQL; DDL exercises", "Design a normalized schema for orders, customers and payments and justify every key and constraint."),
            ("Advanced SQL: CTEs, window functions and incremental (watermark) queries", "PostgreSQL; window-function documentation", "Rewrite a monthly report query as an incremental query partitioned by event date with correct window framing."),
            ("Query optimization: execution plans, indexes, partition pruning and anti-patterns", "EXPLAIN/EXPLAIN ANALYZE; PostgreSQL planner docs", "Diagnose a slow query from its execution plan and cut its runtime by fixing the access path."),
            ("Data types, NULL semantics and defensive SQL (dedup, casts, late-arriving data)", "PostgreSQL casts; data-quality exercises", "Build a defensive load that deduplicates keys, handles NULLs explicitly and rejects malformed rows to a quarantine table."),
        ],
    ),
    2: (
        "Python for data engineering",
        [
            {"title": "Python — Official Tutorial", "url": "https://docs.python.org/3/tutorial/"},
            {"title": "pandas — Documentation", "url": "https://pandas.pydata.org/docs/"},
            {"title": "Apache Parquet — Documentation", "url": "https://parquet.apache.org/documentation/"},
        ],
        [
            ("Pythonic pipeline patterns: iterators, generators, context managers and pure transform functions", "Python 3; pytest", "Refactor a monolithic ETL script into testable generator-based stages with unit tests."),
            ("File formats for data engineering: CSV, JSON, Parquet and Avro (schema, compression, evolution)", "Parquet/Arrow; pandas/pyarrow", "Convert a CSV source to partitioned Parquet and demonstrate columnar scan savings and schema handling."),
            ("Tabular transforms with pandas/Polars: vectorized operations without row loops", "pandas or Polars; Jupyter", "Implement the same cleaning/aggregation logic vectorized and verify row counts reconcile with SQL."),
            ("Production job hygiene: structured logging, retries, exit codes and idempotent writes", "logging/configparser; tenacity-style retry patterns", "Add structured logging, bounded retries and an idempotency key so a re-run produces identical target state."),
        ],
    ),
    3: (
        "Distributed batch processing with Spark",
        [
            {"title": "Apache Spark — Documentation", "url": "https://spark.apache.org/docs/latest/"},
            {"title": "Spark SQL & DataFrames", "url": "https://spark.apache.org/docs/latest/sql-programming-guide.html"},
            {"title": "Delta Lake — Documentation", "url": "https://docs.delta.io/latest/"},
        ],
        [
            ("Spark execution model: partitions, shuffles, stages/tasks and lazy evaluation", "PySpark; Spark Web UI", "Explain a job's DAG from the Spark UI and identify its shuffle stages and spill."),
            ("DataFrame transformations and Spark SQL: joins, aggregations and schema enforcement", "PySpark DataFrame API; Spark SQL", "Build a multi-source join pipeline with explicit schemas and correct join strategy."),
            ("Performance tuning: broadcast joins, salting skewed keys, caching and file sizing", "PySpark; Spark configuration docs", "Fix a skewed join using salting/broadcast and show the improvement in task metrics."),
            ("Delta Lake / Iceberg basics: ACID merges, time travel and schema evolution", "Delta Lake (or Iceberg) on local/S3 storage", "Implement an upsert (MERGE) pipeline with a schema change and roll back using time travel."),
        ],
    ),
    4: (
        "Workflow orchestration with Airflow",
        [
            {"title": "Apache Airflow — Documentation", "url": "https://airflow.apache.org/docs/apache-airflow/stable/"},
            {"title": "Airflow — Tutorial", "url": "https://airflow.apache.org/docs/apache-airflow/stable/tutorial.html"},
            {"title": "Astronomer — Airflow Guides", "url": "https://docs.astronomer.io/learn"},
        ],
        [
            ("DAG design: operators, XComs, task dependencies and idempotent tasks", "Apache Airflow (local/docker)", "Author a DAG with sensor -> extract -> transform -> load tasks that is safe to re-run."),
            ("Scheduling strategies: cron/interval schedules, catchup, backfills and logical dates", "Airflow scheduler; backfill runs", "Backfill three missed logical dates and verify no duplicate rows landed in the target."),
            ("Reliability: retries with backoff, SLAs, pools/quotas and alert callbacks", "Airflow; failure callbacks", "Simulate task failures and demonstrate retry/backoff plus an alert on SLA miss."),
            ("Testing and CI for DAGs: unit tests, airflow db check, dags test and code review gates", "pytest; Airflow test commands", "Add DAG unit tests to CI so a broken DAG fails the build before deployment."),
        ],
    ),
    5: (
        "Streaming systems and event processing",
        [
            {"title": "Apache Kafka — Documentation", "url": "https://kafka.apache.org/documentation/"},
            {"title": "Kafka — Design Documentation", "url": "https://kafka.apache.org/documentation/#design"},
            {"title": "Confluent — Developer Tutorials", "url": "https://developer.confluent.io/"},
        ],
        [
            ("Kafka core model: topics, partitions, producers, retention and ordering guarantees", "Apache Kafka (local/docker); kafka-topics CLI", "Create a partitioned topic and demonstrate per-partition ordering with keyed messages."),
            ("Consumers and offsets: consumer groups, commits, rebalancing and replay", "Kafka consumers; offset management", "Run two consumer-group members, trigger a rebalance and replay from a committed offset safely."),
            ("Schema Registry and data contracts: Avro/Protobuf, compatibility modes and evolution", "Schema Registry; Avro/Protobuf", "Evolve a message schema under BACKWARD compatibility and show an incompatible change being rejected."),
            ("Stream processing patterns: exactly-once semantics, watermarks and late events (Spark/Flink concepts)", "Spark Structured Streaming or Flink docs + local demo", "Build a streaming aggregation that survives a restart without duplicates and handles a late event correctly."),
        ],
    ),
    6: (
        "Warehousing and lakehouse architecture",
        [
            {"title": "Snowflake — Documentation", "url": "https://docs.snowflake.com/"},
            {"title": "BigQuery — Documentation", "url": "https://cloud.google.com/bigquery/docs"},
            {"title": "Apache Iceberg — Documentation", "url": "https://iceberg.apache.org/docs/latest/"},
        ],
        [
            ("OLTP vs OLAP and warehouse architecture: columnar storage, MPP and separation of storage/compute", "Snowflake or BigQuery concepts; trade-off notes", "Write a one-page comparison mapping three workloads to OLTP/OLAP correctly with reasons."),
            ("Dimensional modeling: fact/delta tables, star schemas, SCD Type 1/2 and grain discipline", "SQL modeling exercises", "Model a sales mart at a declared grain with an SCD2 customer dimension."),
            ("Lakehouse formats: Delta Lake, Iceberg and Hudi — merges, partitioning and time travel", "Iceberg/Delta documentation; local table demos", "Evolve a table's partition scheme and schema without rewriting history, then time-travel to a prior snapshot."),
            ("Cost and performance engineering: clustering/partition pruning, result caching and workload management", "Warehouse query profiles (Snowflake/BigQuery)", "Cut a reporting query's scanned bytes/time using pruning/clustering and document the before/after."),
        ],
    ),
    7: (
        "Analytics engineering with dbt",
        [
            {"title": "dbt — Documentation", "url": "https://docs.getdbt.com/docs"},
            {"title": "dbt — Data Tests", "url": "https://docs.getdbt.com/docs/build/data-tests"},
            {"title": "dbt — Snapshots", "url": "https://docs.getdbt.com/docs/build/snapshots"},
        ],
        [
            ("dbt project fundamentals: models, refs/sources, configs and Jinja macros", "dbt Core/Cloud with DuckDB/Postgres", "Scaffold a project with raw sources, staging models and marts wired with ref/source."),
            ("Testing and documentation: generic tests, singular tests, freshness and docs generation", "dbt tests; dbt docs", "Add uniqueness/not-null/relationship tests and generate docs that a teammate can navigate."),
            ("Incremental models and snapshots: merge strategies, unique keys and SCD history capture", "dbt incremental models; snapshots", "Convert a full-refresh model to incremental with a correct unique_key and capture SCD2 history via snapshot."),
            ("CI/CD for analytics code: slim CI, state selection and PR checks", "dbt Cloud CI or GitHub Actions concepts", "Demonstrate state-selected builds so a PR only rebuilds changed models and their children."),
        ],
    ),
    8: (
        "Data quality, lineage and observability",
        [
            {"title": "Great Expectations — Documentation", "url": "https://docs.greatexpectations.io/"},
            {"title": "OpenLineage — Documentation", "url": "https://openlineage.io/docs/"},
            {"title": "OpenMetadata — Documentation", "url": "https://docs.open-metadata.org/latest"},
        ],
        [
            ("Data contracts and validation suites: schema, distribution and referential expectations", "Great Expectations (or dbt tests + checks)", "Codify an expectation suite for a pipeline output and make a deliberately bad batch fail it."),
            ("Freshness, volume and anomaly monitoring with alerting thresholds", "Scheduler checks; alerting webhooks", "Add freshness/volume monitors that alert when a source stops landing data."),
            ("Lineage and cataloging: column-level lineage, ownership and glossary hygiene", "OpenLineage/Marquez or OpenMetadata concepts", "Trace a dashboard metric back to its source columns and document owner + definition."),
            ("Incident response for data: quarantine, replay, backfill and postmortem discipline", "Runbook exercises", "Write and rehearse a replay runbook for a corrupted partition without double-counting downstream."),
        ],
    ),
    9: (
        "Cloud and infrastructure for data systems",
        [
            {"title": "Terraform — Tutorials", "url": "https://developer.hashicorp.com/terraform/tutorials"},
            {"title": "Docker — Get Started", "url": "https://docs.docker.com/get-started/"},
            {"title": "Kubernetes — Documentation", "url": "https://kubernetes.io/docs/home/"},
        ],
        [
            ("Cloud storage and IAM for data: buckets, object metadata, least-privilege roles and lifecycle rules", "AWS/GCP/Azure concepts; policy exercises", "Design bucket + IAM layout for raw/curated zones with least-privilege pipeline roles."),
            ("Infrastructure as code basics: Terraform state, modules and safe apply plans", "Terraform (local backend)", "Provision the storage/IAM layout with Terraform and show a no-op plan on re-apply."),
            ("Containerizing pipelines: Docker images, pinned dependencies and secrets handling", "Docker; .dockerignore/env patterns", "Containerize a pipeline job with pinned deps and prove secrets are not baked into the image."),
            ("Orchestrating batch on Kubernetes concepts: Jobs/CronJobs, resources and retries", "Kubernetes concepts; kind/minikube optional", "Explain how you would run the nightly batch as a CronJob with resource requests and backoff."),
        ],
    ),
    10: (
        "Production data platform capstone",
        [
            {"title": "Airflow — Best Practices", "url": "https://airflow.apache.org/docs/apache-airflow/stable/best-practices.html"},
            {"title": "Spark — Configuration", "url": "https://spark.apache.org/docs/latest/configuration.html"},
            {"title": "dbt — Documentation", "url": "https://docs.getdbt.com/docs"},
        ],
        [
            ("End-to-end platform design: sources, ingestion, storage, transforms, marts and serving", "Architecture document + diagrams", "Produce the architecture document for your capstone platform covering every layer and SLA."),
            ("Reliability engineering: backfills, replay safety, SLOs and on-call runbooks", "Runbooks; scheduler + tests", "Demonstrate a full backfill/replay cycle with reconciliation counts proving no loss/duplication."),
            ("Cost and performance review: query/storage audits and optimization backlog", "Warehouse/Spark metrics", "Present measured before/after optimizations with cost or runtime evidence."),
            ("Capstone delivery: stakeholder demo, documentation and interview storytelling", "Demo script; portfolio README", "Deliver a live demo plus a README that explains design decisions, trade-offs and results."),
        ],
    ),
}

# Days per stage mirroring the other domains (stages 1-5: 20, 6: 18, 7-10: 16 = 182)
STAGE_DAY_COUNTS = {1: 20, 2: 20, 3: 20, 4: 20, 5: 20, 6: 18, 7: 16, 8: 16, 9: 16, 10: 16}


def _alloc_days(total: int, n_concepts: int) -> list[int]:
    base, rem = divmod(total, n_concepts)
    return [base + 1 if i < rem else base for i in range(n_concepts)]


def build_days() -> list[dict]:
    days: list[dict] = []
    for stage_no in range(1, 11):
        stage_title, sources, concepts = STAGES[stage_no]
        for (topic, tools, checkpoint), span in zip(concepts, _alloc_days(STAGE_DAY_COUNTS[stage_no], len(concepts))):
            for phase_no in range(1, span + 1):
                phase_label, instruction = PHASE_CYCLE[phase_no - 1]
                idx = len(days)
                days.append(
                    {
                        "week": idx // 7 + 1,
                        "day": idx % 7 + 1,
                        "stage": stage_no,
                        "stage_title": stage_title,
                        "topic": topic,
                        "tools": tools,
                        "checkpoint": checkpoint,
                        "phase": phase_label,
                        "instruction": instruction,
                        "phase_no": phase_no,
                        "phases": 5,
                        "sources": sources,
                    }
                )
    assert len(days) == 182, len(days)
    return days


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--force", action="store_true", help="Overwrite an existing data_engineer entry")
    args = parser.parse_args()

    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    if "data_engineer" in spec["domains"] and not args.force:
        raise SystemExit("data_engineer already exists in spec (use --force to overwrite)")

    days = build_days()
    spec["domains"]["data_engineer"] = {
        "title": "Data Engineer",
        "db_domain_name": "Data Engineer",
        "stages": 10,
        "concepts": 40,
        "days": days,
    }
    SPEC_PATH.write_text(
        json.dumps(spec, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )
    print(f"data_engineer spec written: {len(days)} days across 10 stages")


if __name__ == "__main__":
    main()
