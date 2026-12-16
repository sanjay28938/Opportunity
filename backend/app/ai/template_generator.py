"""Curated Dual-Pattern Duration-Based Template Plan Generator for OpportunityAI.

Fallback generator triggered when AI provider is unavailable (503/504/429/timeout)
or in mock mode. Produces fully personalized, deterministic plans based on:
- Domain track (Java Developer, Python Developer, Full Stack Web Developer, Data Analyst)
- Roadmap Pattern:
    * Pattern 1 (Score >= 50%): Mastery & Acceleration Track (minimum 5-6 months, fast-tracks into production architecture, APIs, microservices, distributed systems, and enterprise portfolio capstones).
    * Pattern 2 (Score < 50% or unassessed): Foundation Builder Track (minimum 6-8 months, progressive zero-to-hero scaffolding from basic fundamentals to enterprise production engineering).
- Duration track: Calibrated by domain (Full Stack 6-8M, Java 5-7M, Python 5-6M, Data Analyst 5-6M), with 3M supported for fast-track benchmarks.
- Diagnostic starting level: beginner, beginner_plus, intermediate, advanced.
- Checkpoint schedule every 20 days.
- Step Duality: Theory steps include conceptual Q&A drills; coding steps include problem-solving challenges.
"""
from datetime import datetime, timezone, timedelta
from typing import Any
from app.schemas.plan import (
    CheckpointScheduleItem,
    FitLevel,
    PlanResult,
    ProjectIdea,
    ProjectSuggestions,
    Roadmap,
    RoadmapPhase,
    RoadmapStep,
    RoleFit,
    RolesAnalysis,
    SkillGapsAnalysis,
    SkillItem,
)
from app.ai.pattern2_curricula import (
    JAVA_PATTERN_2_CURRICULUM,
    PYTHON_PATTERN_2_CURRICULUM,
)

DOMAIN_TRACK_SPECS: dict[str, dict[str, dict[str, int]]] = {
    "Full Stack Web Developer": {
        "pattern_1": {"duration_months": 6, "phases": 9, "weeks": 26},
        "pattern_2": {"duration_months": 8, "phases": 12, "weeks": 34},
    },
    "Web Developer": {
        "pattern_1": {"duration_months": 6, "phases": 9, "weeks": 26},
        "pattern_2": {"duration_months": 8, "phases": 12, "weeks": 34},
    },
    "Java Developer": {
        "pattern_1": {"duration_months": 5, "phases": 7, "weeks": 22},
        "pattern_2": {"duration_months": 7, "phases": 10, "weeks": 30},
    },
    "Python Developer": {
        "pattern_1": {"duration_months": 5, "phases": 7, "weeks": 22},
        "pattern_2": {"duration_months": 6, "phases": 9, "weeks": 26},
    },
    "Data Analyst": {
        "pattern_1": {"duration_months": 5, "phases": 7, "weeks": 22},
        "pattern_2": {"duration_months": 6, "phases": 9, "weeks": 26},
    },
    "Forward Deployed Engineer": {
        "pattern_1": {"duration_months": 6, "phases": 9, "weeks": 26},
        "pattern_2": {"duration_months": 6, "phases": 9, "weeks": 26},
    },
    "Backend Developer": {
        "pattern_1": {"duration_months": 6, "phases": 9, "weeks": 26},
        "pattern_2": {"duration_months": 6, "phases": 9, "weeks": 26},
    },
    "Data Scientist": {
        "pattern_1": {"duration_months": 6, "phases": 9, "weeks": 26},
        "pattern_2": {"duration_months": 6, "phases": 9, "weeks": 26},
    },
    "AI / Machine Learning Engineer": {
        "pattern_1": {"duration_months": 6, "phases": 9, "weeks": 26},
        "pattern_2": {"duration_months": 6, "phases": 9, "weeks": 26},
    },
    "AI Engineer": {
        "pattern_1": {"duration_months": 6, "phases": 9, "weeks": 26},
        "pattern_2": {"duration_months": 6, "phases": 9, "weeks": 26},
    },
    "Data Engineer": {
        "pattern_1": {"duration_months": 6, "phases": 9, "weeks": 26},
        "pattern_2": {"duration_months": 6, "phases": 9, "weeks": 26},
    },
    "UI/UX Designer": {
        "pattern_1": {"duration_months": 6, "phases": 9, "weeks": 26},
        "pattern_2": {"duration_months": 6, "phases": 9, "weeks": 26},
    },
}


def resolve_domain_key(domain_name: str) -> str | None:
    """Classify a free-text target role into a canonical domain key.

    Returns None when no known domain matches — callers must NOT silently
    fall back to the Full Stack (web) curriculum for unknown roles.
    Order matters: data-scientist/data-engineer must be checked before the
    generic data/ai branches, and FDE before generic engineering terms.
    """
    role = (domain_name or "").lower()
    if "forward deployed" in role or "fde" in role.split() or "(fde)" in role:
        return "fde"
    if "ui/ux" in role or "ux designer" in role or "product designer" in role:
        return "ui_ux"
    if "data scientist" in role:
        return "data_scientist"
    if "data engineer" in role:
        return "data_engineer"
    if "analyst" in role or "analytics" in role:
        return "data_analyst"
    if (
        "machine learning" in role
        or "ai/ml" in role
        or "ai / ml" in role
        or "artificial intelligence" in role
        or role.strip() in ("ai engineer", "ai/ml engineer", "ml engineer")
        or "ai engineer" in role
    ):
        return "ai_ml"
    if "backend" in role:
        return "backend"
    if "java" in role:
        return "java"
    if "python" in role:
        return "python"
    if "full stack" in role or "full-stack" in role or "web developer" in role or "web development" in role:
        return "full_stack"
    return None


_DOMAIN_KEY_TO_SPEC_NAME = {
    "java": "Java Developer",
    "python": "Python Developer",
    "full_stack": "Full Stack Web Developer",
    "data_analyst": "Data Analyst",
    "fde": "Forward Deployed Engineer",
    "backend": "Backend Developer",
    "data_scientist": "Data Scientist",
    "ai_ml": "AI / Machine Learning Engineer",
    "data_engineer": "Data Engineer",
    "ui_ux": "UI/UX Designer",
}


def get_domain_track_spec(domain_name: str, roadmap_pattern: str = "pattern_2") -> dict[str, int]:
    """Returns the calibrated duration, phase count, and weeks for a given domain and pattern."""
    pattern_key = "pattern_1" if roadmap_pattern == "pattern_1" else "pattern_2"
    key = resolve_domain_key(domain_name or "")
    if key and key in _DOMAIN_KEY_TO_SPEC_NAME:
        return DOMAIN_TRACK_SPECS[_DOMAIN_KEY_TO_SPEC_NAME[key]][pattern_key]
    # Legacy substring behaviour for exact spec names (e.g. "Web Developer").
    for d in DOMAIN_TRACK_SPECS:
        if d.lower() in (domain_name or "").lower():
            return DOMAIN_TRACK_SPECS[d][pattern_key]
    # Unknown role: use the Python spec as a neutral duration default only.
    # Phase content for unknown roles is generated generically from the role
    # name (see _generic_domain_outline) — never the web curriculum.
    return DOMAIN_TRACK_SPECS["Python Developer"][pattern_key]


def get_expected_phase_count(duration_months: int) -> int:
    """Returns the expected phase count matching 20-day milestone checkpoints for a given duration."""
    mapping = {
        3: 4,
        4: 6,
        5: 7,
        6: 9,
        7: 10,
        8: 12,
        9: 13,
        12: 18,
    }
    return mapping.get(duration_months, max(4, round((duration_months * 30) / 20)))


def _build_checkpoint_schedule(
    phases: list[RoadmapPhase],
    duration_months: int,
    start_date: datetime,
) -> list[CheckpointScheduleItem]:
    num_checkpoints = len(phases)
    schedule: list[CheckpointScheduleItem] = []

    for idx in range(1, num_checkpoints + 1):
        day_num = idx * 20
        sched_date = (start_date + timedelta(days=day_num)).strftime("%Y-%m-%d")
        phase = phases[idx - 1] if idx - 1 < len(phases) else phases[-1]
        concepts = [t for s in phase.steps for t in s.key_topics][:4]

        schedule.append(
            CheckpointScheduleItem(
                checkpoint_index=idx,
                day_number=day_num,
                scheduled_date=sched_date,
                phase_name=phase.name,
                target_concepts=concepts,
            )
        )
        if idx - 1 < len(phases):
            phases[idx - 1].checkpoint_index = idx

    return schedule


def _make_step(
    title: str,
    desc: str,
    stype: str,
    topics: list[str],
    tasks: list[str],
    check: str,
    theory_q: str | None = None,
    theory_a: str | None = None,
    coding_prob: str | None = None,
) -> RoadmapStep:
    if stype == "learn" and not theory_q:
        topic_highlight = topics[0] if topics else title
        theory_q = f"Q: In {title}, explain the architectural purpose of {topic_highlight} and the trade-offs involved."
        theory_a = f"Self-Check: {check}"
    elif stype == "practice" and not coding_prob:
        topic_highlight = topics[0] if topics else title
        coding_prob = f"Problem: Implement a production-grade module demonstrating {topic_highlight}. Handle boundary edge cases and verify correctness with tests."
    elif stype == "project" and not coding_prob:
        coding_prob = f"Milestone Task: Build and test {title} incorporating {', '.join(topics[:2]) if topics else 'core concepts'}."

    return RoadmapStep(
        title=title,
        description=desc,
        estimated_hours=6,
        type=stype,  # type: ignore
        key_topics=topics,
        practice_tasks=tasks,
        verification_check=check,
        theory_question=theory_q,
        theory_answer=theory_a,
        coding_problem=coding_prob,
    )


# ==============================================================================
# Domain-specific phase outlines for domains without hand-written dual-pattern
# branches above. Tuple = (phase title, goal, key topics). Ordered basic ->
# advanced; the last phase is always the capstone.
# ==============================================================================
DOMAIN_PHASE_OUTLINES: dict[str, list[tuple[str, str, list[str]]]] = {
    "fde": [
        ("Customer Discovery & Workflow Mapping", "Shadow stakeholders, map the current workflow, and agree measurable success criteria before building anything.", ["Stakeholder discovery interviews", "Current-state workflow mapping", "Pain-point prioritization", "Measurable success criteria"]),
        ("Rapid Prototyping with APIs & Data", "Explore customer APIs and data sources, then demo a working prototype within days.", ["API discovery & authentication", "JSON data wrangling", "Prototype data pipelines", "Demo scripting"]),
        ("Solution Architecture Under Constraints", "Design integrations that fit the customer's existing stack, budget, and security rules.", ["Systems thinking", "Integration patterns", "Trade-off analysis", "Build-vs-buy decisions"]),
        ("Frontend Delivery for Stakeholders", "Ship stakeholder-facing screens that non-engineers can validate and react to.", ["Stakeholder-facing UIs", "Dashboard prototyping", "Feedback loops", "Iteration cycles"]),
        ("Backend Services & Integrations", "Build the services, auth, and webhooks behind the prototype.", ["REST API development", "Auth & secrets handling", "Database integration", "Webhooks & events"]),
        ("Data Pipelines & Automation", "Automate the customer's manual data chores with reliable scheduled jobs.", ["ETL pipeline design", "Scheduling & retries", "Data validation", "Observability"]),
        ("AI/ML Integration & MLOps Basics", "Add LLM/AI features behind evaluation and monitoring from day one.", ["LLM API integration", "RAG basics", "Model evaluation", "Deployment & monitoring"]),
        ("Production Hardening & Deployment", "Harden for real users: CI/CD, tests, rollout, rollback, and runbooks.", ["CI/CD pipelines", "Testing strategy", "Rollout & rollback", "Documentation & runbooks"]),
        ("Capstone Client Engagement", "Deliver an end-to-end engagement: demo, impact metrics, and a portfolio case study.", ["End-to-end engagement plan", "Stakeholder demo", "Impact measurement", "Portfolio case study"]),
    ],
    "backend": [
        ("HTTP, APIs & Server Foundations", "Understand the request lifecycle and design REST resources correctly.", ["HTTP protocol & status codes", "REST resource design", "JSON & content negotiation", "Request lifecycle"]),
        ("Language & Framework Core", "Master routing, middleware, validation, and project structure in one framework.", ["Framework routing & middleware", "Request validation", "Dependency injection", "Project structure"]),
        ("Relational Data Modeling with SQL", "Model data with normalized schemas, transactions, and indexes.", ["Schema design & normalization", "Joins & transactions", "Indexes & query plans", "Migrations"]),
        ("Authentication & Authorization", "Secure endpoints with hashing, JWT sessions, and role-based access.", ["Password hashing & JWT", "Sessions & refresh tokens", "RBAC", "OAuth2 basics"]),
        ("Caching, Queues & Background Jobs", "Move slow work off the request path with caches and workers.", ["Redis caching strategies", "Message queues", "Workers & retries", "Idempotency"]),
        ("Testing & API Quality", "Prove behavior with unit and integration tests against real databases.", ["Unit vs integration tests", "Testcontainers", "Contract testing", "Load testing basics"]),
        ("Performance & Scalability", "Profile bottlenecks and scale the service horizontally.", ["Profiling bottlenecks", "Connection pooling", "Horizontal scaling", "Rate limiting"]),
        ("DevOps & Deployment", "Containerize, configure, and deploy the service with CI/CD.", ["Dockerizing services", "CI/CD pipelines", "Environment config & secrets", "Health checks & logging"]),
        ("Capstone Production API", "Ship a documented, deployed multi-module API as a portfolio piece.", ["Multi-module API build", "OpenAPI documentation", "Deployment", "Post-launch monitoring"]),
    ],
    "data_scientist": [
        ("Statistics Foundations for ML", "Build the probability and inference base every model relies on.", ["Descriptive statistics", "Probability & distributions", "Hypothesis testing", "Confidence intervals"]),
        ("Python Scientific Stack", "Become fluent in NumPy, pandas, and visualization workflows.", ["NumPy vectorization", "Pandas wrangling", "Matplotlib & seaborn plotting", "Jupyter workflows"]),
        ("Exploratory Analysis & Feature Engineering", "Interrogate datasets and engineer leakage-free features.", ["EDA methodology", "Feature encoding", "Feature selection", "Leakage avoidance"]),
        ("Supervised Learning", "Train, compare, and interpret regression and classification models.", ["Regression models", "Classification models", "Cross-validation", "Precision, recall & AUC"]),
        ("Unsupervised Learning", "Find structure: clustering, dimensionality reduction, and anomalies.", ["Clustering algorithms", "PCA dimensionality reduction", "Anomaly detection", "Segment interpretation"]),
        ("Model Validation & Experimentation", "Validate honestly and run experiments that support decisions.", ["Train/test strategy", "A/B testing", "Hyperparameter tuning", "Error analysis"]),
        ("Time Series & Forecasting", "Decompose and forecast temporal patterns with evaluation discipline.", ["Trend & seasonality decomposition", "ARIMA basics", "Forecast evaluation", "Reproducible forecasting"]),
        ("Communication & Storytelling", "Turn model output into executive-ready findings.", ["Executive reporting", "Dashboard design", "Model cards", "Presenting insights"]),
        ("Capstone ML Study", "Deliver an end-to-end ML study with a deployed prediction API.", ["End-to-end ML pipeline", "Model deployment API", "Impact report", "Portfolio presentation"]),
    ],
    "ai_ml": [
        ("Deep Learning Foundations", "Perceptrons, activations, backpropagation, and training loops in PyTorch.", ["Perceptrons & activations", "Backpropagation", "Computation graphs", "Training loops in PyTorch"]),
        ("Neural Architectures", "CNNs, RNNs, and Transformers — and when to reach for each.", ["CNNs for vision", "RNNs & sequences", "Transformer attention", "Architecture selection"]),
        ("Training & Regularization", "Make training converge and generalize: optimizers, schedules, normalization.", ["Optimizers & schedules", "Regularization & dropout", "Batch/layer normalization", "Debugging training"]),
        ("Classical ML Pipelines", "Strong sklearn/GBM baselines before deep models.", ["scikit-learn pipelines", "Gradient boosting", "Feature engineering", "Model comparison"]),
        ("LLM Engineering", "Prompting, fine-tuning with LoRA/QLoRA, and evaluation harnesses.", ["Prompt engineering", "LoRA/QLoRA fine-tuning", "Tokenization & context", "Evaluation harnesses"]),
        ("RAG & Vector Search", "Ground LLMs in your data with embeddings and vector databases.", ["Embeddings", "Vector databases", "Chunking strategies", "Retrieval evaluation"]),
        ("MLOps & Model Lifecycle", "Track experiments, version data/models, and watch for drift.", ["Experiment tracking", "Data/model versioning", "CI for ML", "Drift monitoring"]),
        ("Efficient Serving & Optimization", "Quantize and serve models within latency and cost budgets.", ["Quantization", "ONNX/Triton serving", "Batching & latency", "Cost optimization"]),
        ("Capstone AI System", "Ship an evaluated, deployed AI system end to end.", ["End-to-end AI product", "Evaluation report", "Deployment", "Demo & documentation"]),
    ],
    "data_engineer": [
        ("SQL for Data Engineering", "Advanced SQL, windowing, and query optimization for pipelines.", ["Advanced SQL & windowing", "Query optimization", "Schema design", "Incremental loads"]),
        ("Python for Pipelines", "Write reliable, idempotent pipeline code with proper logging.", ["Pipeline coding patterns", "File formats: Parquet & Avro", "Error handling & logging", "Idempotent jobs"]),
        ("Distributed Batch Processing", "Process data at scale with Spark DataFrames and Delta Lake.", ["Spark DataFrames", "Partitioning & shuffles", "Broadcast & skew handling", "Delta Lake basics"]),
        ("Orchestration with Airflow", "Schedule, retry, and backfill pipeline DAGs safely.", ["DAG design", "Sensors & scheduling", "Retries & SLAs", "Backfills"]),
        ("Streaming Systems", "Kafka producers/consumers, offsets, and exactly-once semantics.", ["Kafka producers & consumers", "Consumer groups & offsets", "Schema registry", "Exactly-once semantics"]),
        ("Warehousing & Lakehouse", "Model OLAP data in warehouses and lakehouse formats.", ["OLAP modeling", "Star schema", "Iceberg/Delta formats", "Partitioning & cost"]),
        ("Transformation & Testing with dbt", "Analytics engineering: tested, documented SQL transformations.", ["dbt models & refs", "Tests & documentation", "Snapshots & SCD", "CI for analytics code"]),
        ("Data Quality & Observability", "Contract, validate, and monitor data like a product.", ["Great Expectations suites", "Freshness & volume checks", "Lineage tracking", "Alerting"]),
        ("Capstone Data Platform", "Deliver an end-to-end platform: ingest, model, quality gates, cost review.", ["End-to-end pipeline", "Warehouse modeling", "Quality gates", "Cost/performance review"]),
    ],
    "ui_ux": [
        ("Design Foundations & Visual Language", "Elements, principles, type, and color — with accessibility baked in.", ["Design elements & principles", "Typography systems", "Color theory & contrast", "Layout & hierarchy"]),
        ("User Research & Discovery", "Interview users and synthesize personas and journeys from evidence.", ["User interviews", "Personas & empathy maps", "Journey mapping", "Usability heuristics"]),
        ("Information Architecture & Wireframes", "Structure content and sketch flows before styling anything.", ["Site maps & flows", "Low-fidelity wireframes", "Content structure", "Navigation patterns"]),
        ("Interaction Design & Prototyping", "Design high-fidelity screens and clickable prototype flows in Figma.", ["High-fidelity mockups in Figma", "Prototype flows", "Micro-interactions", "Component states"]),
        ("Design Systems", "Codify components and tokens so products stay consistent.", ["Component libraries", "Design tokens", "Style guides", "Consistency audits"]),
        ("Usability Testing & Iteration", "Run moderated tests, synthesize findings, and iterate.", ["Test planning & scripts", "Running moderated tests", "Findings synthesis", "Iteration prioritization"]),
        ("Design Handoff & Dev Collaboration", "Spec, export, and QA the build with engineers.", ["Specs & redlines", "Asset export", "Design QA", "Feedback handling"]),
        ("Accessibility & Inclusive Design", "Audit against WCAG and design for every user.", ["WCAG guidelines", "Keyboard & focus design", "Inclusive research", "Accessibility audits"]),
        ("Capstone Case Study", "Present an end-to-end product design as a portfolio case study.", ["End-to-end product design", "Case-study narrative", "Portfolio presentation", "Stakeholder review"]),
    ],
}


def _generic_domain_outline(target_role: str) -> list[tuple[str, str, list[str]]]:
    """Domain-named outline for roles outside the known registry.

    Titles always carry the student's own target role — never another
    domain's curriculum.
    """
    stages = [
        "Foundations", "Core Concepts", "Guided Practice", "Applied Projects",
        "Production Skills", "Advanced Practice", "Quality & Testing",
        "Deployment & Portfolio", "Capstone",
    ]
    return [
        (
            f"{target_role} {stage}",
            f"Progressive mastery of {target_role} through {stage.lower()} focused on {target_role} practice.",
            [f"{target_role} fundamentals", f"{target_role} tooling", f"{target_role} workflows", f"{target_role} assessment"],
        )
        for stage in stages
    ]


def _select_outline_phases(
    outline: list[tuple[str, str, list[str]]],
    expected_phase_count: int,
) -> list[tuple[str, str, list[str]]]:
    if expected_phase_count >= len(outline):
        selected = list(outline)
        idx = len(selected)
        while len(selected) < expected_phase_count:
            selected.append(
                (
                    f"Advanced Practice {idx - len(outline) + 1}",
                    "Deepen production mastery with advanced applied practice.",
                    ["Advanced patterns", "Performance tuning", "Edge cases", "Portfolio polish"],
                )
            )
            idx += 1
        return selected
    if expected_phase_count <= 1:
        return [outline[-1]]
    picks = sorted({round(i * (len(outline) - 1) / (expected_phase_count - 1)) for i in range(expected_phase_count)})
    return [outline[i] for i in picks]


# Domain-specific project outlines: (title, problem, use_case, skills, stack, features, milestones, why)
DOMAIN_PROJECT_OUTLINES: dict[str, list[tuple]] = {
    "fde": [
        ("Campus Helpdesk Automation Prototype", "Staff manually triage hundreds of repetitive IT tickets weekly with no tracking.", "University IT helpdesk pilot.", ["API Integration", "Workflow Mapping", "Python", "PostgreSQL"], ["Python/FastAPI", "PostgreSQL", "Docker"], ["Ticket intake form", "Auto-categorization rules", "Technician dashboard"], ["Workflow mapping workshops", "API prototype", "Stakeholder demo"], "Shows discovery-to-delivery ownership in a real customer setting."),
        ("Department Data Integration Dashboard", "Attendance, marks, and fees data live in disconnected spreadsheets across departments.", "Administration reporting consolidation.", ["ETL", "SQL", "Dashboarding", "Stakeholder Management"], ["Python", "PostgreSQL", "Streamlit"], ["Scheduled imports", "Data validation report", "Role-based dashboard"], ["Data audit", "Pipeline build", "Admin UAT"], "Demonstrates deployed value across non-technical stakeholders."),
        ("LLM Support Assistant Pilot", "Students cannot find answers in scattered PDFs and notices.", "FAQ assistant pilot for a college portal.", ["LLM APIs", "RAG", "Evaluation", "Prompt Engineering"], ["Python", "Vector DB", "Docker"], ["Document Q&A", "Source citations", "Feedback capture"], ["Corpus ingestion", "RAG prototype", "Accuracy evaluation"], "Proves AI integration with evaluation discipline."),
    ],
    "backend": [
        ("URL Shortener API with Analytics", "Long links are unusable in print and messages, with no click visibility.", "Marketing link tracking service.", ["REST APIs", "PostgreSQL", "Redis", "JWT Auth"], ["FastAPI/Spring Boot", "PostgreSQL", "Redis", "Docker"], ["Short-link redirects", "Click analytics", "Rate limiting"], ["Schema + migrations", "Authenticated REST APIs", "Load test report"], "Demonstrates complete backend engineering fundamentals."),
        ("Multi-tenant SaaS API", "Small teams need isolated workspaces with role-based access.", "B2B SaaS starter platform.", ["Multi-tenancy", "RBAC", "Testing", "CI/CD"], ["Python/FastAPI", "PostgreSQL", "Docker Compose"], ["Tenant isolation", "RBAC policies", "Audit logs"], ["Data model design", "Auth implementation", "Integration tests"], "Shows production-grade access control thinking."),
        ("Background Job & Notification Service", "Report generation and emails block API responses.", "Async processing for a campus portal.", ["Queues", "Workers", "Retries", "Observability"], ["Redis", "Celery/RQ", "PostgreSQL"], ["Job scheduling", "Retry with backoff", "Dead-letter inspection"], ["Queue setup", "Worker implementation", "Failure drills"], "Proves distributed reliability concepts hands-on."),
    ],
    "data_scientist": [
        ("Student Dropout Risk Model", "Institutions intervene too late because at-risk students are invisible.", "Early-warning system for academic advisors.", ["Python", "scikit-learn", "Statistics", "Visualization"], ["Pandas", "scikit-learn", "Streamlit"], ["Risk scoring", "Feature importance report", "Advisor dashboard"], ["EDA notebook", "Model comparison", "Deployment API"], "Shows end-to-end ML with honest validation."),
        ("Campus Energy Forecaster", "Hostel electricity peaks surprise facility budgets every month.", "Facilities energy planning tool.", ["Time Series", "Forecasting", "Pandas"], ["Python", "Statsmodels", "Plotly"], ["Peak forecasting", "Seasonality decomposition", "Scenario explorer"], ["Data cleaning", "Baseline vs ARIMA", "Forecast report"], "Demonstrates temporal modeling rigor."),
        ("Mess Food Demand Predictor", "Kitchens over-produce or run out because demand swings are unpredictable.", "Canteen production planning.", ["Regression", "Feature Engineering", "EDA"], ["Python", "XGBoost", "Jupyter"], ["Daily demand forecast", "Menu-cycle features", "Waste estimate"], ["Feature build", "Model selection", "Impact summary"], "Proves applied ML on a tangible campus problem."),
    ],
    "ai_ml": [
        ("Document Q&A RAG Assistant", "Users cannot find answers inside large policy/handbook PDFs.", "Internal knowledge assistant.", ["RAG", "Embeddings", "Vector Databases", "Evaluation"], ["Python", "FAISS/pgvector", "LLM API"], ["Chunked retrieval", "Cited answers", "Retrieval metrics"], ["Ingestion pipeline", "Retrieval evaluation", "Chat UI"], "Shows production LLM engineering, not just prompting."),
        ("Image Classification Production Service", "Manual inspection of submitted photos does not scale.", "Automated triage for uploads.", ["CNNs", "PyTorch", "Model Serving", "MLOps"], ["PyTorch", "ONNX", "FastAPI"], ["Class predictions", "Confidence thresholds", "Drift monitor"], ["Training pipeline", "Export & serving", "Monitoring"], "Demonstrates the full ML lifecycle."),
        ("Domain LLM Fine-tune Chatbot", "Generic chatbots answer campus queries incorrectly.", "Specialized support chatbot.", ["Fine-tuning", "LoRA", "Evaluation", "Data Curation"], ["PyTorch", "Transformers", "Docker"], ["Curated dataset", "LoRA adapter", "Golden-set eval"], ["Dataset build", "Fine-tune run", "Eval report"], "Proves fine-tuning and evaluation competence."),
    ],
    "data_engineer": [
        ("Campus Data Warehouse Pipeline", "Attendance, library, and fees data arrive manually every month.", "Unified reporting warehouse.", ["SQL", "ETL", "dbt", "Airflow"], ["Python", "PostgreSQL", "dbt", "Airflow"], ["Scheduled ingestion", "Star schema models", "Quality tests"], ["Source audit", "Pipeline + DAGs", "dbt test suite"], "Shows reliable analytics engineering end to end."),
        ("Streaming Attendance Event Pipeline", "Gate entries are batch-uploaded a day late, hiding absences.", "Real-time attendance analytics.", ["Kafka", "Streaming", "Schema Registry"], ["Kafka", "Spark Streaming", "PostgreSQL"], ["Live event stream", "Consumer-group processing", "Late-event handling"], ["Producer apps", "Streaming job", "Dashboard queries"], "Demonstrates streaming fundamentals hands-on."),
        ("Library Transactions Lakehouse", "Circulation logs in raw files cannot answer utilization questions.", "Library analytics lakehouse.", ["Spark", "Delta Lake", "Data Modeling"], ["PySpark", "Delta Lake", "SQL"], ["Partitioned storage", "Incremental merges", "Utilization marts"], ["Batch ingestion", "Delta merge jobs", "Mart validation"], "Proves distributed processing with ACID table formats."),
    ],
    "ui_ux": [
        ("Campus Food Ordering App Redesign", "Students abandon the canteen app because ordering takes too many steps.", "Mobile ordering redesign case study.", ["UX Research", "Wireframing", "Prototyping", "Usability Testing"], ["Figma", "FigmaJam"], ["Research synthesis", "Clickable prototype", "Test findings"], ["Interviews & personas", "Hi-fi prototype", "Usability test"], "Shows full research-to-test design process."),
        ("Hostel Complaint Flow Redesign", "Complaints get lost across paper registers and phone calls.", "Digital complaint journey redesign.", ["Journey Mapping", "Interaction Design", "Design Systems"], ["Figma", "Design tokens"], ["Status tracking screens", "Component library", "Handoff specs"], ["Current-state mapping", "Redesign", "Dev handoff"], "Demonstrates systems thinking in service design."),
        ("Faculty Dashboard Design System", "Every faculty tool screen looks and behaves differently.", "Shared dashboard component system.", ["Design Systems", "Accessibility", "Visual Design"], ["Figma", "WCAG"], ["Component library", "Token palette", "Accessibility audit"], ["Audit existing screens", "System build", "A11y check"], "Proves scalable, inclusive design craft."),
    ],
}


def _build_domain_projects(domain_key: str) -> ProjectSuggestions:
    ideas = []
    for (title, problem, use_case, skills, stack, features, milestones, why) in DOMAIN_PROJECT_OUTLINES[domain_key]:
        ideas.append(
            ProjectIdea(
                title=title,
                problem_statement=problem,
                real_world_use_case=use_case,
                required_skills=skills,
                suggested_stack=stack,
                key_features=features,
                milestones=milestones,
                why_resume_worthy=why,
            )
        )
    return ProjectSuggestions(projects=ideas)


def generate_template_plan(profile: Any) -> PlanResult:
    """Generates a curated template plan tailored deterministically by domain, pattern, and duration."""
    if isinstance(profile, dict):
        p_data = profile
    elif hasattr(profile, "model_dump"):
        p_data = profile.model_dump()
    elif hasattr(profile, "__dict__"):
        p_data = {k: v for k, v in profile.__dict__.items() if not k.startswith("_")}
    else:
        p_data = {}

    target_role = p_data.get("target_role", "Python Developer")

    # Pattern Selection: Pattern 1 if score >= 50, Pattern 2 otherwise
    diagnostic_score = p_data.get("diagnostic_score")
    roadmap_pattern = p_data.get("roadmap_pattern")
    if not roadmap_pattern:
        if diagnostic_score is not None:
            try:
                numeric_score = float(diagnostic_score)
                roadmap_pattern = "pattern_1" if numeric_score >= 50.0 else "pattern_2"
            except (ValueError, TypeError):
                roadmap_pattern = "pattern_2"
        else:
            roadmap_pattern = "pattern_2"

    domain_spec = get_domain_track_spec(target_role, roadmap_pattern)
    raw_duration = p_data.get("duration_months")
    # If explicitly passed in p_data and it's valid, respect it; otherwise use domain spec
    if raw_duration is not None and int(raw_duration) in (3, 4, 5, 6, 7, 8, 9, 10, 12):
        duration_months = int(raw_duration)
    else:
        duration_months = domain_spec["duration_months"]

    expected_phase_count = get_expected_phase_count(duration_months)

    starting_level = p_data.get("starting_level", "beginner")
    pattern_name = (
        "Pattern 1 (Mastery & Acceleration Track)"
        if roadmap_pattern == "pattern_1"
        else "Pattern 2 (Foundation Builder Track)"
    )

    # Domain classification via canonical resolver. Unknown roles resolve to
    # None and take the generic domain-named outline — never the web branch.
    domain_key = resolve_domain_key(target_role)
    is_java = domain_key == "java"
    is_data = domain_key == "data_analyst"
    is_python = domain_key == "python"
    is_web = domain_key == "full_stack"
    is_outline_domain = domain_key in DOMAIN_PHASE_OUTLINES

    # 1. Roles Analysis
    if is_web:
        roles_analysis = RolesAnalysis(
            roles=[
                RoleFit(
                    role_name="Full Stack Web Developer",
                    fit_level="high",
                    reasons=[
                        f"Strong conceptual match for Full Stack Web Developer under {pattern_name}.",
                        f"Targeting structured advancement through {expected_phase_count} milestone phases.",
                    ],
                    strengths=[
                        "Systematic problem solving",
                        "Core architectural potential",
                        "Structured learning capacity",
                    ],
                ),
                RoleFit(
                    role_name="Data Analyst",
                    fit_level="medium",
                    reasons=[
                        "Complementary analytical track for data-driven web applications and telemetry.",
                        "Enables full product lifecycle engineering.",
                    ],
                    strengths=[
                        "Database schema modeling",
                        "Analytical query optimization",
                        "Data visualization",
                    ],
                ),
            ]
        )
    elif is_data:
        roles_analysis = RolesAnalysis(
            roles=[
                RoleFit(
                    role_name="Data Analyst",
                    fit_level="high",
                    reasons=[
                        f"Strong conceptual match for Data Analyst under {pattern_name}.",
                        f"Targeting structured advancement through {expected_phase_count} milestone phases.",
                    ],
                    strengths=[
                        "Statistical reasoning",
                        "Data transformation pipelines",
                        "Insight extraction",
                    ],
                ),
                RoleFit(
                    role_name="Full Stack Web Developer",
                    fit_level="medium",
                    reasons=[
                        "Complementary engineering track for shipping data-driven dashboards and APIs.",
                        "Broadens product-facing software engineering competency.",
                    ],
                    strengths=[
                        "API integration",
                        "UI state presentation",
                        "Defensive data handling",
                    ],
                ),
            ]
        )
    else:
        roles_analysis = RolesAnalysis(
            roles=[
                RoleFit(
                    role_name=target_role,
                    fit_level="high",
                    reasons=[
                        f"Strong conceptual match for {target_role} under {pattern_name}.",
                        f"Targeting structured advancement through {expected_phase_count} milestone phases.",
                    ],
                    strengths=[
                        "Systematic problem solving",
                        "Core architectural potential",
                        "Structured learning capacity",
                    ],
                ),
                RoleFit(
                    role_name=f"Associate {target_role}",
                    fit_level="medium" if roadmap_pattern == "pattern_2" else "high",
                    reasons=[
                        f"Ideal entry-level alignment for campus placement and engineering internships.",
                        "Syllabus addresses core competencies required by tier-1 hiring managers.",
                    ],
                    strengths=[
                        "Clean code discipline",
                        "Modular system decomposition",
                        "Defensive error handling",
                    ],
                ),
            ]
        )

    # 2. Skill Gaps Analysis
    existing_strengths: list[SkillItem] = []
    missing_skills: list[SkillItem] = []
    partial_skills: list[SkillItem] = []

    if is_java:
        if roadmap_pattern == "pattern_1":
            existing_strengths = [
                SkillItem(skill="Core Java & OOP", priority="high", reason="Mastered class inheritance, polymorphism, and basic mechanics."),
                SkillItem(skill="Basic Collections", priority="medium", reason="Comfortable with ArrayList and HashMap lookups."),
            ]
            missing_skills = [
                SkillItem(skill="Spring Boot 3 REST Architecture", priority="high", reason="Essential for enterprise backend engineering."),
                SkillItem(skill="Hibernate/JPA Optimization", priority="high", reason="Critical for scalable relational data persistence without N+1 queries."),
                SkillItem(skill="Microservices & Event Streaming", priority="medium", reason="Required for distributed enterprise architectures."),
            ]
            partial_skills = [
                SkillItem(skill="Multi-threading & Virtual Threads", priority="high", reason="Needs production Project Loom concurrency patterns."),
                SkillItem(skill="Docker & TestContainers", priority="medium", reason="Needs containerized integration testing experience."),
            ]
        else:
            existing_strengths = [
                SkillItem(skill="Logical Problem Solving", priority="high", reason="Demonstrates good algorithmic thinking."),
                SkillItem(skill="Basic Computer Science Fundamentals", priority="medium", reason="Understanding of memory and program structure."),
            ]
            missing_skills = [
                SkillItem(skill="Core Java OOP & Syntax Mastery", priority="high", reason="Must master encapsulation, interfaces, and exception handling."),
                SkillItem(skill="Java Collections Framework", priority="high", reason="Must understand Lists, Sets, and Map data structures."),
                SkillItem(skill="Spring Boot Basics", priority="high", reason="Foundation for creating production web endpoints."),
            ]
            partial_skills = [
                SkillItem(skill="Control Flow & Debugging", priority="high", reason="Needs guided drills diagnosing stack traces and runtime exceptions."),
                SkillItem(skill="Relational SQL Databases", priority="medium", reason="Needs practice writing normalized SQL queries and joins."),
            ]

    elif is_data:
        if roadmap_pattern == "pattern_1":
            existing_strengths = [
                SkillItem(skill="Basic SQL & Aggregations", priority="high", reason="Solid querying, filtering, and grouping foundations."),
                SkillItem(skill="Python Tabular Data Basics", priority="medium", reason="Comfortable importing data and running exploratory operations."),
            ]
            missing_skills = [
                SkillItem(skill="Advanced SQL Window Functions", priority="high", reason="Crucial for cohort analysis, rolling metrics, and period-over-period deltas."),
                SkillItem(skill="Vectorized Pandas & DuckDB", priority="high", reason="Required for high-performance in-memory analytical pipelines."),
                SkillItem(skill="Executive Dashboarding with Streamlit", priority="medium", reason="Key for stakeholder communication and KPI storytelling."),
            ]
            partial_skills = [
                SkillItem(skill="Statistical Hypothesis Testing", priority="high", reason="Needs hands-on A/B experimentation and regression modeling."),
                SkillItem(skill="Data Modeling & Dimensional Warehousing", priority="medium", reason="Needs star schema design and ETL ingestion patterns."),
            ]
        else:
            existing_strengths = [
                SkillItem(skill="Analytical Reasoning", priority="high", reason="Good capacity for identifying data patterns and anomalies."),
                SkillItem(skill="Basic Spreadsheet Analytics", priority="medium", reason="Familiarity with tabular row/column layouts and formulas."),
            ]
            missing_skills = [
                SkillItem(skill="SQL Querying & Multi-Table Joins", priority="high", reason="Core prerequisite for querying relational databases."),
                SkillItem(skill="Python for Data Analysis (Pandas/NumPy)", priority="high", reason="Fundamental for modern automated data manipulation."),
                SkillItem(skill="Data Visualization & Charting", priority="medium", reason="Essential for communicating trends and outlier analysis."),
            ]
            partial_skills = [
                SkillItem(skill="Data Cleaning & Missing Value Hygiene", priority="high", reason="Needs structured practice handling nulls, duplicates, and bad formats."),
                SkillItem(skill="Business Metric Calculation", priority="medium", reason="Needs guidance calculating conversion rates and customer cohorts."),
            ]

    elif is_python:
        if roadmap_pattern == "pattern_1":
            existing_strengths = [
                SkillItem(skill="Python Syntax & Data Structures", priority="high", reason="Clean grasp of lists, dicts, functions, and standard libraries."),
                SkillItem(skill="Basic Scripting & File I/O", priority="medium", reason="Can automate basic file operations and data parsing."),
            ]
            missing_skills = [
                SkillItem(skill="AsyncIO & High-Concurrency APIs", priority="high", reason="Mandatory for high-throughput modern Python microservices."),
                SkillItem(skill="FastAPI & Pydantic v2 Architecture", priority="high", reason="Primary framework for production REST services and validation."),
                SkillItem(skill="SQLAlchemy 2.0 & PostgreSQL Persistence", priority="high", reason="Critical for asynchronous ORM database management."),
            ]
            partial_skills = [
                SkillItem(skill="Pytest Automation & Test Fixtures", priority="medium", reason="Needs rigorous integration testing and mock coverage."),
                SkillItem(skill="Docker Containerization & Celery Queues", priority="medium", reason="Needs distributed asynchronous job processing experience."),
            ]
        else:
            existing_strengths = [
                SkillItem(skill="Logical Algorithmic Thinking", priority="high", reason="Good foundation in step-by-step program reasoning."),
                SkillItem(skill="Basic Programming Concepts", priority="medium", reason="Understands variables, conditions, and basic logic."),
            ]
            missing_skills = [
                SkillItem(skill="Python Core Syntax & Control Flow", priority="high", reason="Must master indentation, loops, and error diagnosis."),
                SkillItem(skill="Object-Oriented Python (Classes & Methods)", priority="high", reason="Core prerequisite for scalable code organization."),
                SkillItem(skill="RESTful API Development with FastAPI", priority="high", reason="Essential for backend web services and API endpoints."),
            ]
            partial_skills = [
                SkillItem(skill="Error Handling (try-except)", priority="high", reason="Needs drills catching specific exceptions and writing robust code."),
                SkillItem(skill="Database Interaction with SQLite/Postgres", priority="medium", reason="Needs guided practice running CRUD queries and migrations."),
            ]

    elif is_outline_domain:
        # Registry-competency driven gaps for FDE/Backend/Data Scientist/
        # AI-ML/Data Engineer/UI-UX: missing skills come verbatim from the
        # authoritative domain registry, never from another domain.
        _registry_id_by_key = {
            "fde": 5, "backend": 6, "data_scientist": 7,
            "ai_ml": 8, "data_engineer": 9, "ui_ux": 10,
        }
        competencies: list[str] = []
        try:
            from app.services.domain_registry import get_domain_registry_entry

            entry = get_domain_registry_entry(_registry_id_by_key[domain_key])
            if entry:
                competencies = list(entry.suggested_competencies)
        except Exception:
            competencies = []
        if not competencies:
            competencies = [t for _, _, topics in DOMAIN_PHASE_OUTLINES[domain_key] for t in topics][:5]
        profile_skills = [s for s in (p_data.get("skills") or []) if isinstance(s, str)][:2]
        existing_strengths = [
            SkillItem(skill=s, priority="high", reason=f"Declared existing {domain_key} skill from onboarding.")
            for s in profile_skills
        ] or [
            SkillItem(skill="Logical Problem Solving", priority="high", reason="Demonstrates good algorithmic and analytical thinking."),
        ]
        missing_skills = [
            SkillItem(skill=c, priority="high", reason=f"Core {target_role} competency required by the domain curriculum.")
            for c in competencies[:3]
        ]
        partial_skills = [
            SkillItem(skill=c, priority="medium", reason=f"Developing {target_role} competency built out in later phases.")
            for c in competencies[3:5]
        ]

    elif domain_key is None:
        # Unknown/free-text role: generic gaps named after the role itself.
        existing_strengths = [
            SkillItem(skill="Logical Problem Solving", priority="high", reason="Demonstrates good algorithmic thinking."),
        ]
        missing_skills = [
            SkillItem(skill=f"{target_role} Core Fundamentals", priority="high", reason=f"Foundation skills for {target_role}."),
            SkillItem(skill=f"{target_role} Guided Practice", priority="high", reason=f"Supervised applied practice in {target_role}."),
            SkillItem(skill=f"{target_role} Production Projects", priority="medium", reason=f"Portfolio-grade production work in {target_role}."),
        ]
        partial_skills = [
            SkillItem(skill="Debugging & Problem Solving", priority="medium", reason="Needs structured diagnostic drills."),
        ]

    else:  # Full Stack Web Developer
        if roadmap_pattern == "pattern_1":
            existing_strengths = [
                SkillItem(skill="JavaScript ES6+ & Basic React", priority="high", reason="Familiar with components, hooks, and modern frontend syntax."),
                SkillItem(skill="Responsive HTML/CSS & Tailwind", priority="medium", reason="Can build modern responsive layouts cleanly."),
            ]
            missing_skills = [
                SkillItem(skill="Strict TypeScript Generics & Zod", priority="high", reason="Standard for robust production enterprise codebases."),
                SkillItem(skill="Next.js App Router & Server Components", priority="high", reason="Modern hybrid SSR/SSG full-stack architecture."),
                SkillItem(skill="Prisma ORM & PostgreSQL Relational Modeling", priority="high", reason="Essential for type-safe database schemas and transactions."),
            ]
            partial_skills = [
                SkillItem(skill="Server State & TanStack Query", priority="high", reason="Needs optimistic updates and cache invalidation patterns."),
                SkillItem(skill="Authentication (NextAuth / JWT) & Docker", priority="medium", reason="Needs production session management and containerization."),
            ]
        else:
            existing_strengths = [
                SkillItem(skill="JavaScript & Web Fundamentals", priority="high", reason="Basic understanding of JavaScript syntax and browser interactions."),
                SkillItem(skill="Visual Design Sense", priority="medium", reason="Good eye for layout balance and user interfaces."),
            ]
            missing_skills = [
                SkillItem(skill="Semantic HTML5 & CSS3 Box Model", priority="high", reason="The foundation of accessible, responsive web interfaces."),
                SkillItem(skill="Modern JavaScript Logic & DOM Events", priority="high", reason="Core programming engine for dynamic web interactivity."),
                SkillItem(skill="React Component Architecture & State", priority="high", reason="Primary frontend library required by junior developer roles."),
            ]
            partial_skills = [
                SkillItem(skill="CSS Flexbox & Grid Systems", priority="high", reason="Needs guided practice building complex responsive layouts."),
                SkillItem(skill="Asynchronous JavaScript & Fetch API", priority="medium", reason="Needs drills consuming JSON APIs and handling errors."),
            ]

    skill_gaps = SkillGapsAnalysis(
        existing_strengths=existing_strengths,
        missing_skills=missing_skills,
        partial_skills=partial_skills,
    )

    # 3. Roadmap Phases (Strictly Basic -> Intermediate -> Advanced Progression)
    phases: list[RoadmapPhase] = []
    total_weeks = 12 if duration_months == 3 else 24 if duration_months == 6 else duration_months * 4

    # ------------------ OUTLINE DOMAINS (FDE/Backend/DataSci/AI-ML/DataEng/UIUX) ------------------
    if is_outline_domain or domain_key is None:
        # Produce phase_raw in the shared contract consumed below:
        # (phase_title, goal, [(step_title, desc, type, topics, tasks, check), ...])
        _outline = DOMAIN_PHASE_OUTLINES.get(domain_key or "") or _generic_domain_outline(target_role)
        _selected = _select_outline_phases(_outline, expected_phase_count)
        phase_raw = []
        for _idx, (_title, _goal, _topics) in enumerate(_selected, start=1):
            _is_last = _idx == len(_selected)
            phase_raw.append((
                f"Phase {_idx}: {_title}",
                _goal,
                [
                    (f"{_title} - Core Concepts", _goal, "learn", list(_topics), [f"Complete concept drills for {_topics[0]}", f"Write a one-page explainer on {_topics[1]}"], f"Pass quick checks covering: {', '.join(_topics[:3])}"),
                    (f"{_title} - Hands-on Drills", f"Apply {_title.lower()} through guided practical exercises and a graded mini-drill.", "project" if _is_last else "practice", list(_topics[:3]), [f"Build the {_title} guided exercise", "Verify output against the acceptance criteria"], f"Exercise demonstrates: {', '.join(_topics[:2])}"),
                    (f"{_title} - Review & Checkpoint Prep", f"Consolidate {_title.lower()} before the milestone checkpoint assessment.", "learn", list(_topics[2:]), [f"Solve mixed review problems on: {', '.join(_topics[:2])}", "Self-assess against the phase checklist"], f"Review covers: {', '.join(_topics[2:])}"),
                ],
            ))
    # ------------------ JAVA CURRICULA ------------------
    elif is_java:
        if roadmap_pattern == "pattern_1":
            if duration_months == 3:
                phase_raw = [
                    ("Phase 1: Modern Java 21, Concurrency & Virtual Threads", "Master Project Loom virtual threads, pattern matching, records, and lock-free concurrency.",
                     [("Modern Java 21 Language Features", "Adopt records, sealed classes, pattern matching, and strict generics.", "learn", ["Java 21 Records & Pattern Matching", "Sealed Classes & Interfaces", "Generic Bounded Type Parameters"], ["Implement generic entity repository", "Refactor data carriers to immutable records"], "Compiler verifies exhaustive pattern matching"),
                      ("Virtual Threads & Asynchronous I/O", "Build high-throughput parallel services using Project Loom.", "practice", ["Virtual Threads (Executors.newVirtualThreadPerTaskExecutor)", "CompletableFuture chaining", "Structured Concurrency API"], ["Process 10,000 simulated HTTP requests with virtual threads", "Chain asynchronous database calls"], "Benchmark shows virtual threads handle 10k tasks without OOM"),
                      ("Memory Model & Thread Safety", "Prevent data races using atomic primitives and concurrent collections.", "practice", ["ConcurrentHashMap internals", "AtomicReference and LongAdder", "Thread-safe singleton patterns"], ["Implement thread-safe token bucket rate limiter", "Write multi-threaded concurrency unit test"], "Concurrency test passes with zero race conditions")]),
                    ("Phase 2: Production Spring Boot 3 & Microservice Core", "Build high-performance REST microservices with Spring Data JPA and caching.",
                     [("Spring Boot 3 REST Architecture", "Design clean REST endpoints with Jakarta bean validation and global errors.", "learn", ["@RestController and @RequestMapping", "Jakarta Bean Validation @NotNull, @Size", "Global Exception Handler @ControllerAdvice"], ["Create POST /orders endpoint with validation", "Handle 400 Bad Request with standardized error JSON"], "Controller tests return 201 on valid body"),
                      ("High-Performance Spring Data JPA", "Optimize database persistence and avoid N+1 query traps.", "practice", ["Entity graph fetching (@EntityGraph)", "Paginated derived queries & JPQL", "HikariCP connection pool tuning"], ["Model Order-OrderItem relationship", "Write paginated query with join fetch"], "Hibernate SQL logs confirm zero N+1 query overhead"),
                      ("Redis Caching & Response Acceleration", "Accelerate hot read queries using distributed Redis caching.", "practice", ["Spring Cache abstraction (@Cacheable, @CacheEvict)", "RedisTemplate and key serialization", "Cache TTL and stale data handling"], ["Cache product catalog queries with 10-minute TTL", "Evict cache on product update"], "Cache hit response latency drops below 15ms")]),
                    ("Phase 3: Distributed Security, Messaging & Testing", "Implement stateless JWT security, RabbitMQ/Kafka message queues, and TestContainers.",
                     [("Spring Security 6 & JWT Auth", "Secure endpoints with stateless JSON Web Tokens and role checks.", "learn", ["SecurityFilterChain configuration", "JWT token generation and claims parsing", "OncePerRequestFilter authentication filter"], ["Implement POST /auth/login issuing JWT", "Protect private endpoints with Bearer auth"], "Secured endpoint returns 401 without Bearer token"),
                      ("Asynchronous Event Messaging", "Decouple services using message broker queues and events.", "practice", ["RabbitMQ / Kafka producer and consumer", "Dead-letter queues and retry mechanisms", "Idempotent event processing"], ["Publish OrderPlacedEvent to message queue", "Consume event asynchronously in notification worker"], "Queue consumer receives and processes message successfully"),
                      ("TestContainers & JUnit 5 Testing", "Write rigorous integration tests running against real Dockerized PostgreSQL.", "practice", ["TestContainers PostgreSQLContainer", "JUnit 5 @SpringBootTest", "Mockito service mocking"], ["Write 12 integration tests with TestContainers", "Achieve >= 80% branch coverage on service layer"], "All integration tests pass against live containerized database")]),
                    ("Phase 4: Cloud Native Deployment, Observability & Capstone", "Deliver a production-ready, containerized microservice system with metrics.",
                     [("Docker Containerization & Multi-Stage Builds", "Package the Java runtime into a minimal, secure container.", "project", ["Dockerfile multi-stage build pattern", "JVM container memory tuning (-XX:+UseContainerSupport)", "Docker Compose multi-service network"], ["Write Dockerfile for Spring Boot microservice", "Assemble Docker Compose with PostgreSQL & Redis"], "Container starts cleanly and passes health check"),
                      ("Production Observability & Metrics", "Expose readiness/liveness checks, Prometheus metrics, and structured logs.", "practice", ["Spring Boot Actuator health endpoints", "Micrometer metric counters and timers", "Structured JSON logging with Logback"], ["Configure /actuator/health readiness check", "Instrument checkout API with Micrometer timer"], "Prometheus scrapes /actuator/prometheus successfully"),
                      ("Enterprise Capstone Delivery", "Deliver complete production service with OpenAPI docs and README.", "project", ["Springdoc OpenAPI Swagger UI", "End-to-end integration test execution", "Recruiter-ready portfolio documentation"], ["Publish Swagger UI at /swagger-ui.html", "Run full integration verification"], "All integration tests pass end-to-end")]),
                ]
            else:
                phase_defs = [
                    ("Phase 1: Modern Java 21 & High-Performance Collections", "Master records, sealed types, pattern matching, and custom collections."),
                    ("Phase 2: Concurrency, Multi-threading & Virtual Threads", "Build concurrent systems with Project Loom, virtual threads, and atomic locks."),
                    ("Phase 3: Spring Boot 3 Microservices & Clean Architecture", "Design modular services with clean domain boundaries and DTO validation."),
                    ("Phase 4: High-Performance JPA, Hibernate & PostgreSQL", "Optimize relational queries, indexing, and connection pooling."),
                    ("Phase 5: Enterprise Security & Identity Management", "Implement Spring Security 6, JWT token signing, and role-based permissions."),
                    ("Phase 6: Asynchronous Event-Driven Architecture", "Publish and consume events using message queues with retries and dead letters."),
                    ("Phase 7: Testing Rigor & Quality Engineering", "Achieve >= 80% test coverage with JUnit 5, Mockito, and TestContainers."),
                    ("Phase 8: Caching, Resilience & Distributed Patterns", "Implement Redis caching, circuit breakers with Resilience4j, and rate limiting."),
                    ("Phase 9: Enterprise Capstone & Production Launch", "Deploy containerized microservices with Actuator metrics, Swagger, and CI/CD."),
                    ("Phase 10: Advanced Distributed Systems & Placement Mastery", "Master distributed transactions, Saga patterns, and mock placement interviews."),
                ]
                phase_raw = []
                for p_idx, (p_title, p_goal) in enumerate(phase_defs[:expected_phase_count], start=1):
                    phase_raw.append((
                        p_title,
                        p_goal,
                        [
                            (f"{p_title.split(':')[1].strip()} - Core Architecture", f"Master advanced production concepts required for {p_title}.", "learn", [f"Java Enterprise Architecture Module {p_idx}", "Production Design Standards", "Performance Optimization"], [f"Implement technical drill for Phase {p_idx}", "Solve 2 challenge engineering exercises"], f"Architecture principles verified for Phase {p_idx}"),
                            (f"{p_title.split(':')[1].strip()} - Practical Implementation", f"Implement robust working modules and unit tests for {p_title}.", "practice", ["Design patterns", "Error handling & boundary checks", "Thread safety & scalability"], ["Code end-to-end service module", "Write automated unit test coverage"], "Automated test suite validates correctness"),
                            (f"{p_title.split(':')[1].strip()} - Integration & Checkpoint Prep", f"Verify system integration in preparation for Checkpoint {p_idx} evaluation.", "project" if p_idx in (4, 7, 9, 10) else "practice", ["Integration validation", "Latency benchmarking", "Production readiness checks"], ["Run integration test suite", f"Review Checkpoint {p_idx} syllabus concepts"], f"Ready for 20-day Checkpoint {p_idx} assessment"),
                        ]
                    ))
        else:  # Java Pattern 2 (Foundation Builder Track: Basic -> Intermediate -> Advanced)
            if duration_months == 3:
                phase_raw = [
                    ("Phase 1: Core Java Syntax, Control Flow & Debugging", "Master fundamental Java mechanics, types, loops, and learn to debug common errors.",
                     [("Java Syntax, Variables & Primitives", "Understand data types, variables, arithmetic, and basic I/O.", "learn", ["Primitive data types (int, double, boolean)", "Variable declaration and scope", "Scanner user input and output formatting"], ["Write a console application calculating student grades", "Implement tax calculation with conditionals"], "Program compiles and produces expected output"),
                      ("Loops, Conditionals & Debugging Drills", "Master control flow and diagnose common syntax/runtime errors.", "practice", ["if-else and switch expressions", "for, while, and do-while loops", "Reading stack traces and fixing NullPointerException"], ["Solve 5 loop drills (reversing arrays, finding max/min)", "Debug 3 intentional code errors in sample code"], "All 5 loop challenges execute without errors"),
                      ("Methods & Modular Code", "Decompose logic into reusable methods with proper parameters and returns.", "practice", ["Method signatures, parameters, and return types", "Pass-by-value semantics in Java", "Method overloading basics"], ["Refactor console app into reusable helper methods", "Write unit method testing input boundaries"], "Helper methods return accurate results across boundary inputs")]),
                    ("Phase 2: Object-Oriented Programming & Collections", "Build object models with classes, encapsulation, and manipulate data with collections.",
                     [("Classes, Objects & Encapsulation", "Define domain entities with constructors, getters, and private fields.", "learn", ["Classes, instances, and the new keyword", "Constructors and this reference", "Encapsulation with private fields and getters/setters"], ["Create a Student and Course domain model", "Enforce validation in setter methods"], "Object attributes cannot be mutated outside validation rules"),
                      ("Inheritance, Interfaces & Polymorphism", "Share behavior cleanly through class hierarchies and contracts.", "practice", ["Class inheritance (extends) and super()", "Interfaces and implementation contracts", "Method overriding and @Override annotation"], ["Build a PaymentProcessor interface with CreditCard and UPI classes", "Demonstrate polymorphic processor execution"], "Interface methods execute correct subclass logic"),
                      ("Java Collections: ArrayList & HashMap", "Store and query in-memory lists and key-value records.", "practice", ["ArrayList CRUD operations and iteration", "HashMap key-value mapping and lookups", "Handling NoSuchElementException safely"], ["Build an in-memory student registry with ArrayList and HashMap", "Implement search by student ID"], "Registry returns correct record on ID lookup")]),
                    ("Phase 3: Relational SQL & Spring Boot 3 REST Core", "Connect Java applications to relational databases and create working REST endpoints.",
                     [("SQL Queries & Relational Tables", "Write basic SQL to query, filter, and join relational tables.", "learn", ["Primary keys, foreign keys, and table schemas", "SELECT queries with WHERE and ORDER BY", "INNER and LEFT JOIN across related tables"], ["Write schema for course enrollment system", "Join students and enrollments tables"], "SQL queries return matching relational rows"),
                      ("Spring Boot 3 REST Controller Essentials", "Build working RESTful controllers returning JSON responses.", "practice", ["@RestController and @GetMapping/@PostMapping", "Handling path variables and request bodies", "HTTP response status codes (200, 201, 404)"], ["Create REST controller for student resources", "Return ResponseEntity with appropriate status code"], "GET and POST endpoints respond with valid JSON"),
                      ("Data Persistence with Spring Data JPA", "Persist entities automatically into relational database with JPA.", "practice", ["@Entity and @Table annotations", "JpaRepository interface methods", "Database migrations with Flyway or schema-ddl"], ["Define StudentEntity with generated ID", "Implement repository save and findById operations"], "Entity records persist cleanly across application restarts")]),
                    ("Phase 4: Guided Full-Stack Java Capstone & Testing", "Assemble a complete backend CRUD service with automated tests and documentation.",
                     [("Writing Automated Tests with JUnit 5", "Write unit tests verifying service logic and controller routes.", "practice", ["JUnit 5 @Test and assertions", "Mockito @Mock and @InjectMocks", "Testing success and error exception paths"], ["Write 8 unit tests for service layer", "Verify controller returns 404 on missing entity"], "All JUnit 5 unit tests pass cleanly"),
                      ("Guided Capstone Project Build", "Build a complete Campus Course Enrollment or Hostel Management backend.", "project", ["Layered architecture (controllers, services, repositories)", "CRUD endpoints (Create, Read, Update, Delete)", "Global exception handling with @ControllerAdvice"], ["Build complete course enrollment workflow", "Add search, filter, and pagination support"], "Complete CRUD workflow verified via Postman or Swagger"),
                      ("Portfolio README & Deployment", "Package your Java application into a JAR and publish to GitHub.", "project", ["Maven/Gradle clean package execution", "Writing a comprehensive project README", "Publishing clean repository with commit history"], ["Build executable JAR file", "Publish recruiter-ready GitHub repository"], "Repository includes clear architecture and setup guide")]),
                ]
            else:
                phase_defs = [
                    ("Phase 1: Java Syntax, Variables, Types & Primitives", "Master fundamental Java syntax, data types, variables, and basic arithmetic."),
                    ("Phase 2: Conditionals, Loops & Defensive Debugging", "Master if-else conditions, while/for loops, and learn to diagnose common exceptions."),
                    ("Phase 3: Methods, Arrays & Modular Programming", "Decompose programs into reusable methods, work with arrays, and pass parameters."),
                    ("Phase 4: Object-Oriented Java: Classes & Encapsulation", "Model domain objects using classes, private fields, constructors, and getters/setters."),
                    ("Phase 5: Inheritance, Interfaces & Polymorphism", "Implement inheritance hierarchies, abstract contracts with interfaces, and polymorphic dispatch."),
                    ("Phase 6: Java Collections Framework & Generics", "Store and query data with ArrayList, HashSet, HashMap, and write generic classes."),
                    ("Phase 7: Relational SQL & Spring Boot 3 Core APIs", "Design relational database tables and expose RESTful endpoints with Spring Boot."),
                    ("Phase 8: Spring Data JPA, Hibernate & PostgreSQL", "Map entity relationships (1-to-many), write JPQL queries, and execute transactions."),
                    ("Phase 9: Spring Security 6 & JWT Token Authentication", "Protect private endpoints with JSON Web Tokens, password hashing, and role checks."),
                    ("Phase 10: Docker Packaging, Unit Testing & Capstone Launch", "Achieve test coverage with JUnit 5, package into Docker, and deliver a production capstone."),
                ]
                phase_raw = []
                for p_idx, (p_title, p_goal) in enumerate(phase_defs[:expected_phase_count], start=1):
                    curric = JAVA_PATTERN_2_CURRICULUM.get(p_idx)
                    clean_phase_title = p_title.split(":")[1].strip() if ":" in p_title else p_title
                    if curric:
                        phase_raw.append((
                            p_title,
                            p_goal,
                            [
                                (
                                    f"{clean_phase_title} - Core Concepts & Syntax",
                                    f"Guided conceptual walkthrough and syntax foundations for {p_title}.",
                                    "learn",
                                    curric["concepts"],
                                    curric["tasks"],
                                    curric["check"],
                                    curric["theory_q"],
                                    curric["theory_a"],
                                    None,
                                ),
                                (
                                    f"{clean_phase_title} - Hands-on Practice",
                                    f"Write working code drills with step-by-step guidance for {p_title}.",
                                    "practice",
                                    curric["concepts"][1:4],
                                    curric["tasks"],
                                    curric["check"],
                                    None,
                                    None,
                                    curric["coding_prob"],
                                ),
                                (
                                    f"{clean_phase_title} - Review & Checkpoint Prep",
                                    f"Consolidate learning in preparation for Checkpoint {p_idx} evaluation.",
                                    "project" if p_idx in (4, 7, 9, 10) else "practice",
                                    curric["concepts"][:3],
                                    ["Solve review challenge problem", f"Review Checkpoint {p_idx} syllabus topics"],
                                    f"Ready for 20-day Checkpoint {p_idx} assessment",
                                    None,
                                    None,
                                    f"Milestone Review: Solve comprehensive drill covering {', '.join(curric['concepts'][:2])}.",
                                ),
                            ],
                        ))
                    else:
                        phase_raw.append((
                            p_title,
                            p_goal,
                            [
                                (f"{clean_phase_title} - Step-by-Step Concepts", f"Guided explanation of core fundamentals for {p_title}.", "learn", ["Syntax & Semantics", "Standard Libraries", "Error Debugging Guides"], ["Complete guided coding drill", "Work through 2 beginner exercises"], f"Concept comprehension verified for Phase {p_idx}"),
                                (f"{clean_phase_title} - Hands-on Practice", f"Write working code drills with step-by-step guidance for {p_title}.", "practice", ["Hands-on syntax drills", "Step-by-step error fixing", "Code commenting standards"], ["Implement practical exercise", "Verify edge case handling"], "Practice drill runs cleanly without errors"),
                                (f"{clean_phase_title} - Review & Checkpoint Prep", f"Consolidate learning in preparation for Checkpoint {p_idx} evaluation.", "project" if p_idx in (4, 7, 9, 10) else "practice", ["Knowledge review", "Sample questions walkthrough", "Checkpoint syllabus prep"], ["Solve review challenge problem", f"Review Checkpoint {p_idx} syllabus topics"], f"Ready for 20-day Checkpoint {p_idx} assessment"),
                            ],
                        ))

    # ------------------ DATA ANALYST CURRICULA ------------------
    elif is_data:
        if roadmap_pattern == "pattern_1":
            if duration_months == 3:
                phase_raw = [
                    ("Phase 1: Advanced SQL Analytics & Dimensional Warehousing", "Master complex analytical SQL, window functions, cohort retention, and star schema modeling.",
                     [("SQL Window Functions & Analytical Framing", "Compute running totals, moving averages, and ranks across partitions.", "practice", ["ROW_NUMBER(), RANK(), DENSE_RANK()", "LEAD() and LAG() period-over-period delta", "PARTITION BY and sliding window frames"], ["Calculate 7-day rolling revenue average", "Rank top 3 products per region"], "Window query returns correct moving metrics"),
                      ("Cohort Analysis & CTE Optimization", "Structure multi-step conversion funnel queries using chained CTEs.", "practice", ["WITH chained Common Table Expressions", "Customer retention cohort matrix", "Query EXPLAIN execution plan tuning"], ["Write multi-step user conversion funnel query", "Optimize slow query using index scan"], "Funnel query runs with clean execution plan"),
                      ("Dimensional Modeling & Star Schema", "Design fact and dimension tables for high-throughput reporting.", "learn", ["Fact vs Dimension table separation", "Surrogate keys and slowly changing dimensions", "DuckDB / PostgreSQL analytical storage"], ["Design e-commerce analytics star schema", "Load 100k rows into DuckDB and query aggregations"], "Star schema queries execute in under 100ms")]),
                    ("Phase 2: High-Performance Python Data Engineering", "Build automated, vectorized data pipelines using Pandas and NumPy.",
                     [("Vectorized Transformations with Pandas", "Clean, filter, and transform millions of rows without Python loops.", "learn", ["Vectorized column operations and boolean indexing", "Memory reduction with categorical dtypes", "Multi-index grouping and unstacking"], ["Clean messy e-commerce transactions dataset", "Optimize memory usage by >= 50% using dtypes"], "Data pipeline processes dataset with zero loops"),
                      ("Automated ETL Pipelines & Ingestion", "Automate daily data ingestion, validation, and database loading.", "practice", ["SQLAlchemy read_sql and to_sql batching", "Data validation with Pandera schemas", "Automated error alerting and logging"], ["Build automated daily sales ETL pipeline", "Validate row schema constraints with Pandera"], "ETL pipeline runs end-to-end without errors"),
                      ("Time Series & Seasonality Decomposition", "Analyze trends, seasonal cycles, and compute moving forecasts.", "practice", ["pd.to_datetime, dt accessor and resampling", "Rolling statistics and exponential smoothing", "Statsmodels seasonal_decompose"], ["Decompose 2 years of daily revenue data", "Generate 30-day baseline moving forecast"], "Time-series decomposition charts output cleanly")]),
                    ("Phase 3: Statistical Inference & Experimentation", "Design A/B tests, calculate statistical significance, and build regression models.",
                     [("Hypothesis Testing & A/B Experimentation", "Evaluate statistical significance between treatment and control cohorts.", "learn", ["Two-sample t-test and Mann-Whitney U test", "Chi-Square test for conversion rate independence", "p-values, alpha thresholds, and power analysis"], ["Run A/B test analysis on conversion rates", "Calculate minimum required sample size"], "Statistical test output correctly interprets p-value"),
                      ("Predictive Regression & Feature Modeling", "Model continuous and categorical outcomes using Scikit-Learn.", "practice", ["Linear and Logistic regression pipelines", "Feature scaling and one-hot encoding", "RMSE, MAE, and ROC-AUC evaluation"], ["Train customer churn predictor on tabular features", "Evaluate feature importance rankings"], "Model achieves >= 0.78 ROC-AUC score"),
                      ("Exploratory Data Profiling & Insights", "Produce diagnostic visualizations highlighting outliers and correlations.", "practice", ["Seaborn heatmap and pairplot distributions", "IQR outlier detection and winsorization", "Executive KPI summary metrics"], ["Create diagnostic EDA Jupyter notebook", "Formulate 5 actionable business recommendations"], "Visualizations clearly highlight key trends")]),
                    ("Phase 4: Executive BI Dashboards & Capstone Portfolio", "Build interactive stakeholder dashboards with Streamlit and deliver a recruiter portfolio.",
                     [("Interactive Dashboarding with Streamlit & Plotly", "Build web-based executive dashboards with live filters and charts.", "project", ["Streamlit st.dataframe and st.plotly_chart", "Interactive sidebar filters (date range, segment)", "Session caching with @st.cache_data"], ["Build 3-tab interactive executive KPI dashboard", "Wire live dynamic filters to charts"], "Dashboard updates responsively on filter change"),
                      ("Executive Presentation & Metric Storytelling", "Translate analytical findings into executive-ready recommendations.", "practice", ["Executive summary structure", "Translating data anomalies into business ROI", "Writing concise slide-deck bullets"], ["Write 1-page executive brief on findings", "Record 3-minute video presentation"], "Executive brief contains actionable ROI insights"),
                      ("Portfolio Case Study Publication", "Publish reproducible case study on GitHub with clean documentation.", "project", ["Clean GitHub repository structure", "Jupyter notebook with markdown narrative", "README with findings and screenshots"], ["Publish case study on GitHub with findings", "Include installation and reproduction instructions"], "Portfolio includes clear business insights")]),
                ]
            else:
                phase_defs = [
                    ("Phase 1: Advanced SQL & Data Extraction Architecture", "Master window functions, CTEs, and execution plan optimization."),
                    ("Phase 2: Data Modeling, Warehousing & DuckDB ETL", "Design star schemas, dimensional models, and automated ingestion."),
                    ("Phase 3: High-Performance Data Wrangling with Pandas", "Clean and reshape tabular data using vectorized operations."),
                    ("Phase 4: Exploratory Data Analysis & Statistical Profiling", "Identify distributions, correlations, and anomalies with Seaborn."),
                    ("Phase 5: Inferential Statistics & A/B Testing", "Design experiments, test significance, and calculate confidence intervals."),
                    ("Phase 6: Predictive Modeling & Regression Analytics", "Train regression models, engineer features, and interpret coefficients."),
                    ("Phase 7: Time-Series Analysis & Financial Forecasting", "Analyze seasonal cycles, trends, and generate moving projections."),
                    ("Phase 8: BI Visualization & Stakeholder Storytelling", "Design interactive dashboards with Plotly and executive UX principles."),
                    ("Phase 9: Enterprise Analytics Capstone & Executive Brief", "Publish an interactive analytics web app and documented portfolio."),
                ]
                phase_raw = []
                for p_idx, (p_title, p_goal) in enumerate(phase_defs[:expected_phase_count], start=1):
                    phase_raw.append((
                        p_title,
                        p_goal,
                        [
                            (f"{p_title.split(':')[1].strip()} - Advanced Methods", f"Study advanced methodologies and analytical techniques for {p_title}.", "learn", [f"Analytics Architecture Module {p_idx}", "Statistical Methods", "Data Engineering Standards"], [f"Implement practical analytical drill for Phase {p_idx}", "Solve 2 data analysis challenges"], f"Analytical methods verified for Phase {p_idx}"),
                            (f"{p_title.split(':')[1].strip()} - Practical Execution", f"Execute queries, pipelines, and models for {p_title}.", "practice", ["Pipeline execution", "Data hygiene & validation", "Metric calculation"], ["Build end-to-end analytical notebook", "Validate calculation against baseline totals"], "Calculations match ground-truth metrics"),
                            (f"{p_title.split(':')[1].strip()} - Insights & Checkpoint Prep", f"Synthesize insights in preparation for Checkpoint {p_idx} evaluation.", "project" if p_idx in (4, 7, 9) else "practice", ["Insight synthesis", "Visualization polish", "Checkpoint syllabus prep"], ["Produce summary charts", f"Review Checkpoint {p_idx} syllabus topics"], f"Ready for 20-day Checkpoint {p_idx} assessment"),
                        ]
                    ))
        else:  # Data Analyst Pattern 2 (Foundation Builder Track: Basic -> Intermediate -> Advanced)
            if duration_months == 3:
                phase_raw = [
                    ("Phase 1: SQL Foundations & Data Querying", "Master fundamental SQL queries, row filtering, sorting, and aggregate functions.",
                     [("SQL Queries & Row Filtering", "Write SELECT statements with WHERE conditions and ORDER BY sorting.", "learn", ["SELECT specific columns vs SELECT *", "WHERE filters (=, >, <, LIKE, IN, BETWEEN)", "ORDER BY ascending/descending and LIMIT"], ["Query customer table for active users in specific city", "Sort orders by transaction amount descending"], "Query returns expected filtered rows"),
                      ("SQL Aggregations & Grouping", "Calculate summary metrics across categories using GROUP BY.", "practice", ["COUNT, SUM, AVG, MIN, MAX functions", "GROUP BY column categories", "HAVING filter on aggregated metrics"], ["Calculate total revenue per product category", "Find categories with more than 50 orders using HAVING"], "Aggregations match ground-truth totals"),
                      ("Table Joins & Multi-Table Queries", "Combine data from related tables using INNER and LEFT JOINs.", "practice", ["Primary keys and foreign key relationships", "INNER JOIN matching records", "LEFT JOIN preserving left table rows and handling NULLs"], ["Join customers and orders tables to view purchase details", "Identify customers who have never placed an order"], "Joined query correctly maps customer names to orders")]),
                    ("Phase 2: Python Data Basics & Pandas DataFrames", "Learn basic Python syntax and inspect tabular data with Pandas.",
                     [("Python Basics for Data Analysis", "Understand Python variables, lists, dictionaries, and importing libraries.", "learn", ["Variables and basic types (int, float, str)", "Lists, dictionaries, and iterating data", "Importing pandas as pd and numpy as np"], ["Write Python script calculating basic statistics", "Parse list of customer dictionaries"], "Python script runs cleanly without syntax errors"),
                      ("Loading & Inspecting Data with Pandas", "Load CSV files into Pandas DataFrames and inspect columns and shapes.", "practice", ["pd.read_csv and df.head()", "df.info(), df.describe(), df.shape", "Selecting single and multiple columns"], ["Load real-world sales CSV dataset", "Inspect data types and summary statistics"], "DataFrame loads and displays summary statistics correctly"),
                      ("Data Cleaning & Handling Missing Values", "Diagnose and fix null values, duplicates, and inaccurate data types.", "practice", ["df.isnull().sum() and df.dropna()", "Filling missing values with df.fillna(mean/median)", "df.drop_duplicates() and type conversion with .astype()"], ["Clean dirty customer sales dataset", "Impute missing order amounts with median"], "Cleaned DataFrame contains zero unhandled nulls")]),
                    ("Phase 3: Exploratory Visualization & Business Insights", "Create informative charts using Matplotlib and Seaborn to communicate findings.",
                     [("Data Visualization with Matplotlib", "Build line charts, bar graphs, and histograms.", "learn", ["plt.plot for trend lines", "plt.bar for category comparisons", "plt.hist for distribution analysis"], ["Plot monthly revenue trend over 12 months", "Create bar chart comparing sales by department"], "Charts render with clear titles and labeled axes"),
                      ("Statistical Charting with Seaborn", "Identify distributions and relationships with box plots and heatmaps.", "practice", ["sns.boxplot for detecting outliers", "sns.scatterplot for correlations", "sns.heatmap for correlation matrices"], ["Create box plot identifying pricing outliers", "Generate correlation heatmap of numeric variables"], "Heatmap highlights strongest correlated variables cleanly"),
                      ("Formulating Business Insights", "Translate data charts into practical business takeaways and recommendations.", "practice", ["Identifying key revenue drivers", "Segmenting high-value vs low-value customers", "Writing concise executive takeaways"], ["Draft 3 actionable recommendations based on sales data", "Present findings with annotated charts"], "Recommendations address core business questions accurately")]),
                    ("Phase 4: Guided Analytics Case Study & Presentation", "Execute a complete end-to-end data analysis project from raw CSV to executive slides.",
                     [("End-to-End Analytics Workflow", "Clean, query, and analyze an authentic e-commerce or campus dataset.", "project", ["Data hygiene and validation checks", "Summary SQL queries and Pandas aggregations", "Chart generation and visual polish"], ["Perform end-to-end analysis on 5,000-row transaction dataset", "Calculate customer lifetime value and churn rates"], "Analysis pipeline executes with clean reproducible outputs"),
                      ("Executive Slide Deck & Storytelling", "Structure findings into a clear, professional presentation for stakeholders.", "practice", ["Problem-Insight-Recommendation narrative structure", "Selecting the right chart for the right audience", "Writing non-technical executive summaries"], ["Create 5-slide executive presentation of findings", "Include clear ROI and operational suggestions"], "Slide deck presents findings clearly without jargon"),
                      ("Portfolio Publication & Documentation", "Publish your Jupyter notebook and project README on GitHub.", "project", ["Organizing notebook with markdown explanations", "Writing an outstanding project README", "Pushing clean repository to GitHub"], ["Publish complete case study repository on GitHub", "Include screenshots of charts and executive summary"], "Portfolio includes clear business insights")]),
                ]
            else:
                phase_defs = [
                    ("Phase 1: Spreadsheet Data Foundations & Structured Tables", "Master row/column mechanics, spreadsheet formulas, and data hygiene basics."),
                    ("Phase 2: SQL Foundations: Data Querying & Filtering", "Master SELECT queries, WHERE filtering, operators, and ORDER BY sorting."),
                    ("Phase 3: SQL Aggregations, GROUP BY & Table Joins", "Compute summary statistics, grouping, HAVING filters, and multi-table relational joins."),
                    ("Phase 4: Python Programming Essentials for Analytics", "Learn Python variables, lists, dictionaries, loops, and math libraries."),
                    ("Phase 5: Data Cleaning & Wrangling with Pandas", "Inspect DataFrames, handle nulls, filter rows, and reshape tabular datasets."),
                    ("Phase 6: Exploratory Data Visualization with Seaborn", "Plot distributions, correlation heatmaps, and outlier box plots."),
                    ("Phase 7: Advanced Analytical SQL & Window Functions", "Compute rolling averages, period-over-period deltas, and cohort retention matrices."),
                    ("Phase 8: Business KPI Dashboards with Streamlit", "Build interactive stakeholder dashboards with dynamic date and category filters."),
                    ("Phase 9: End-to-End Analytics Capstone & Executive Storytelling", "Deliver a complete reproducible analytics portfolio case study and executive brief."),
                ]
                phase_raw = []
                for p_idx, (p_title, p_goal) in enumerate(phase_defs[:expected_phase_count], start=1):
                    phase_raw.append((
                        p_title,
                        p_goal,
                        [
                            (f"{p_title.split(':')[1].strip()} - Step-by-Step Concepts", f"Guided explanation of core fundamentals for {p_title}.", "learn", [f"Data Analytics Topic {p_idx}", "Tabular Hygiene", "Query Best Practices"], [f"Complete guided data drill for Phase {p_idx}", "Work through 2 beginner exercises"], f"Concept comprehension verified for Phase {p_idx}"),
                            (f"{p_title.split(':')[1].strip()} - Hands-on Practice", f"Write working queries and analysis scripts for {p_title}.", "practice", ["Hands-on data drills", "Step-by-step query optimization", "Result validation"], ["Implement practical data exercise", "Verify calculation correctness"], "Practice script runs cleanly without errors"),
                            (f"{p_title.split(':')[1].strip()} - Review & Checkpoint Prep", f"Consolidate learning in preparation for Checkpoint {p_idx} evaluation.", "project" if p_idx in (4, 7, 9) else "practice", ["Knowledge review", "Sample questions walkthrough", "Checkpoint syllabus prep"], ["Solve review challenge problem", f"Review Checkpoint {p_idx} syllabus topics"], f"Ready for 20-day Checkpoint {p_idx} assessment"),
                        ]
                    ))

    # ------------------ PYTHON DEVELOPER CURRICULA ------------------
    elif is_python:
        if roadmap_pattern == "pattern_1":
            if duration_months == 3:
                phase_raw = [
                    ("Phase 1: Advanced Python Data Model & Asynchronous I/O", "Master generators, decorators, context managers, and high-performance asyncio event loops.",
                     [("Python Data Model & Metaprogramming", "Implement custom dunder methods, class decorators, and descriptor protocols.", "learn", ["Dunder methods (__enter__, __exit__, __call__)", "Custom function and class decorators with wraps", "Type annotations and typing generics (TypeVar, Generic)"], ["Build custom timing and retry decorator", "Implement type-safe caching descriptor"], "Type checker passes with strict typing enabled"),
                      ("High-Concurrency AsyncIO & Event Loops", "Build non-blocking concurrent services using Python's asyncio module.", "practice", ["asyncio.gather, TaskGroups, and semaphores", "Non-blocking HTTP requests with httpx", "Async context managers and streams"], ["Scrape 50 web pages concurrently with rate limit semaphore", "Stream async database query results"], "Concurrent benchmark completes 50 requests in under 2 seconds"),
                      ("Memory Optimization & Profiling", "Profile CPU and memory bottlenecks using cProfile and tracemalloc.", "practice", ["tracemalloc for memory leak diagnosis", "cProfile and snakeviz flamegraphs", "Using __slots__ for memory footprint reduction"], ["Profile memory usage of 100k domain objects", "Reduce memory consumption by >= 40% with __slots__"], "Memory profile confirms reduced object footprint")]),
                    ("Phase 2: Scalable FastAPI Microservices & Pydantic v2", "Design high-throughput RESTful microservices with automated validation and dependency injection.",
                     [("FastAPI Dependency Injection Architecture", "Decouple database sessions, auth checks, and service layers with Depends().", "learn", ["Depends() hierarchy and sub-dependencies", "Yield dependencies for automatic resource cleanup", "Global exception handlers for HTTPException"], ["Implement reusable get_db and get_current_user dependencies", "Create custom exception handler for business validation"], "Route tests succeed using dependency overrides"),
                      ("High-Performance Pydantic v2 Models", "Validate and serialize complex nested JSON request/response payloads.", "practice", ["field_validator and model_validator modes", "ConfigDict with strict serialization rules", "Computed fields and alias generators"], ["Define nested Order and OrderItem schemas with validation", "Serialize ORM models to JSON without circular refs"], "Pydantic validator catches invalid currency amounts reliably"),
                      ("Asynchronous SQLAlchemy 2.0 Persistence", "Execute asynchronous relational database queries with connection pooling.", "practice", ["AsyncSession and create_async_engine", "select() statements with joinedload()", "Alembic async database migrations"], ["Write async repository with pagination and sorting", "Generate and apply Alembic migration"], "Database queries execute asynchronously without blocking event loop")]),
                    ("Phase 3: Distributed Caching, Background Queues & Testing", "Implement Redis caching, Celery/Arq background task queues, and Pytest coverage.",
                     [("Distributed Redis Caching & Rate Limiting", "Accelerate endpoints and protect services with distributed token buckets.", "learn", ["Redis SET/GET with TTL and key prefixing", "Distributed lock pattern with redlock", "Sliding window rate limiter algorithm"], ["Implement 60-second Redis cache for expensive query", "Add token bucket rate limiter to public endpoints"], "Cache hit response latency drops below 10ms"),
                      ("Asynchronous Task Workers with Celery / Arq", "Offload long-running computations to background worker processes.", "practice", ["Task definitions and broker configuration", "Delayed tasks and retry on failure", "Dead-letter handling for failed jobs"], ["Create background PDF report generation task", "Configure automatic retry with exponential backoff"], "Worker process picks up and completes task successfully"),
                      ("Enterprise Test Automation with Pytest", "Write comprehensive unit and integration tests with fixtures and test databases.", "practice", ["pytest fixtures (session, module, function scopes)", "httpx AsyncClient for async route testing", "pytest-cov achieving >= 80% coverage"], ["Write 15 async tests against test PostgreSQL database", "Achieve >= 80% statement coverage"], "All 15 tests pass with required coverage badge")]),
                    ("Phase 4: Cloud Native Dockerization & Capstone Launch", "Package the microservice stack with Docker and deliver an enterprise portfolio project.",
                     [("Multi-Stage Production Docker Packaging", "Build minimal, secure Docker images using non-root users.", "project", ["Dockerfile multi-stage build pattern", "uv / poetry dependency caching in Docker", "docker-compose multi-container topology (App, Postgres, Redis)"], ["Write production Dockerfile with non-root security", "Orchestrate full stack with docker-compose up"], "Docker container starts cleanly and passes health check"),
                      ("Application Observability & Structured Logs", "Instrument service with Prometheus metrics, health checks, and JSON logging.", "practice", ["Prometheus client counters and histograms", "Structured JSON logging with structlog", "/health and /metrics endpoints"], ["Instrument API routes with request duration histogram", "Configure structured logging with request ID tracing"], "Prometheus scrapes /metrics successfully"),
                      ("Enterprise Capstone Portfolio Launch", "Deliver complete production backend system with full documentation.", "project", ["Comprehensive OpenAPI specification (/docs)", "Postman collection with automated test scripts", "Recruiter-ready GitHub repository with architectural README"], ["Publish interactive API docs and Postman collection", "Run complete end-to-end integration verification"], "All integration tests pass end-to-end")]),
                ]
            else:
                phase_defs = [
                    ("Phase 1: Advanced Python Data Model & Concurrency", "Master generators, decorators, context managers, and async event loops."),
                    ("Phase 2: FastAPI Microservices & Pydantic v2 Architecture", "Design modular services with clean dependencies, DTO validation, and error handlers."),
                    ("Phase 3: Asynchronous Database Persistence with SQLAlchemy 2.0", "Execute async queries, optimize indexes, and run Alembic migrations."),
                    ("Phase 4: Distributed Caching, Redis & Rate Limiting", "Accelerate query performance with Redis caching and sliding window limiters."),
                    ("Phase 5: Background Task Queues with Celery & Workers", "Offload heavy computations to asynchronous background worker queues."),
                    ("Phase 6: Testing Rigor & Quality Engineering with Pytest", "Achieve >= 80% test coverage with async fixtures, mocks, and test databases."),
                    ("Phase 7: Cloud Native Dockerization & CI/CD Pipelines", "Build multi-stage Docker images and automate test pipelines with GitHub Actions."),
                    ("Phase 8: Production Observability, Metrics & Telemetry", "Instrument services with Prometheus metrics, structured logs, and health checks."),
                    ("Phase 9: Enterprise Python Capstone & Production Launch", "Deploy a complete production microservice with live docs and architecture writeup."),
                ]
                phase_raw = []
                for p_idx, (p_title, p_goal) in enumerate(phase_defs[:expected_phase_count], start=1):
                    phase_raw.append((
                        p_title,
                        p_goal,
                        [
                            (f"{p_title.split(':')[1].strip()} - Core Mastery", f"Master advanced production concepts required for {p_title}.", "learn", [f"Python Architecture Module {p_idx}", "Production Design Standards", "Performance Tuning"], [f"Implement hands-on drill for Phase {p_idx}", "Solve 2 challenge exercises"], f"Phase {p_idx} self-check criteria verified"),
                            (f"{p_title.split(':')[1].strip()} - Practical Implementation", f"Build working modules and test coverage for {p_title}.", "practice", ["Implementation patterns", "Error handling & validation", "Edge case coverage"], ["Code end-to-end module", "Write automated unit tests"], "Unit test coverage validates correctness"),
                            (f"{p_title.split(':')[1].strip()} - Integration & Checkpoint Prep", f"Integrate components in preparation for Checkpoint {p_idx} assessment.", "project" if p_idx in (4, 7, 9) else "practice", ["Integration verification", "Performance benchmark", "Code review standards"], ["Run integration test suite", f"Verify Checkpoint {p_idx} syllabus concepts"], f"Ready for 20-day Checkpoint {p_idx} assessment"),
                        ]
                    ))
        else:  # Python Pattern 2 (Foundation Builder Track: Basic -> Intermediate -> Advanced)
            if duration_months == 3:
                phase_raw = [
                    ("Phase 1: Python Syntax, Data Types & Debugging Drills", "Master fundamental Python syntax, lists, dictionaries, loops, and learn to fix syntax errors.",
                     [("Python Syntax, Variables & Basic Types", "Understand variables, integers, floats, strings, and formatted output.", "learn", ["Variables and naming conventions", "String operations and f-string formatting", "User input with input() and type casting"], ["Write a console calculator with input validation", "Format receipt output using f-strings"], "Program runs and calculates accurate arithmetic results"),
                      ("Conditionals, Loops & Debugging Drills", "Master if-elif-else statements, for/while loops, and error diagnosis.", "practice", ["if, elif, else logical conditions", "for and while loops with range()", "Reading traceback errors and fixing IndentationErrors"], ["Solve 5 loop drills (filtering lists, summing numbers)", "Debug 3 intentional syntax errors in sample code"], "All 5 loop challenges execute without errors"),
                      ("Lists, Dictionaries & Data Structures", "Store and query collections of records using core Python data structures.", "practice", ["List indexing, slicing, append(), and pop()", "Dictionary key-value lookups and methods", "Iterating over dictionaries with .items()"], ["Build in-memory student gradebook using dictionaries", "Implement search by student name"], "Gradebook returns accurate student average and grades")]),
                    ("Phase 2: Functions, Modularity & OOP Foundations", "Decompose programs into reusable functions, handle errors, and learn OOP classes.",
                     [("Functions, Arguments & Return Values", "Write reusable modular functions with parameters and return values.", "learn", ["def syntax, parameters, and return statements", "Default arguments and keyword arguments", "Local vs global variable scope"], ["Decompose gradebook app into reusable helper functions", "Write functions with default parameters"], "Functions return accurate outputs across various inputs"),
                      ("Error Handling with try-except", "Handle unexpected inputs gracefully without crashing the program.", "practice", ["try, except, finally blocks", "Catching specific errors (ValueError, KeyError)", "Raising custom exceptions"], ["Wrap user input in try-except validation loop", "Handle missing dictionary keys safely"], "Program handles invalid inputs without crashing"),
                      ("Classes, Objects & Methods", "Model real-world entities using classes, __init__, and instance methods.", "practice", ["class definition and __init__ constructor", "self parameter and instance attributes", "Instance methods modifying object state"], ["Create a BankAccount class with deposit and withdraw methods", "Prevent overdraft with conditional validation"], "BankAccount methods update balance correctly and prevent overdraft")]),
                    ("Phase 3: SQL Databases & FastAPI CRUD Endpoints", "Connect a FastAPI application to a SQLite database and create working REST endpoints.",
                     [("SQL Queries & SQLite Database Basics", "Create tables and write basic queries to store and retrieve data.", "learn", ["CREATE TABLE, primary keys, and data types", "SELECT, INSERT, UPDATE, DELETE queries", "Using SQLite with Python's sqlite3 module"], ["Create database table for tasks / notes", "Insert sample records and query with filter"], "SQL queries execute and return matching database rows"),
                      ("FastAPI Route Handlers & JSON Responses", "Build simple REST endpoints returning JSON responses.", "practice", ["FastAPI app initialization and running with uvicorn", "@app.get and @app.post route decorators", "Query parameters and path parameters"], ["Build GET /items and POST /items routes", "Test endpoints using FastAPI interactive /docs"], "Endpoints return valid JSON and status 200 OK"),
                      ("Pydantic Request Validation", "Validate incoming JSON request bodies using Pydantic schemas.", "practice", ["Pydantic BaseModel definition", "Field types and required attributes", "Handling 422 validation errors"], ["Create request schema for item creation", "Validate title length and positive price"], "Invalid request payloads return descriptive 422 error JSON")]),
                    ("Phase 4: Guided Capstone API & Automated Testing", "Build a guided CRUD API with Pytest test cases and clean documentation.",
                     [("Writing Unit Tests with Pytest", "Write automated tests verifying API routes and status codes.", "practice", ["Pytest test function naming conventions", "TestClient from fastapi.testclient", "assert statements checking status codes and JSON"], ["Write 8 unit tests for API endpoints", "Test success and validation error paths"], "All unit tests pass successfully"),
                      ("Guided Capstone Project Build", "Assemble a complete Task & Project Management REST API.", "project", ["Layered structure (routes, database models, schemas)", "CRUD endpoints (Create, Read, Update, Delete)", "Error handling with HTTPException"], ["Build complete CRUD workflows for Task resources", "Add status filtering (completed / pending)"], "Complete CRUD workflow verified via interactive /docs"),
                      ("Portfolio README & GitHub Publication", "Document your project with clear instructions for recruiters.", "project", ["Writing an effective project README.md", "Documenting API endpoints with sample requests", "Pushing clean repository to GitHub"], ["Write comprehensive project README", "Publish clean repository with commit history"], "Repository includes clear architecture and setup guide")]),
                ]
            else:
                phase_defs = [
                    ("Phase 1: Python Programming Fundamentals & Logic", "Learn syntax rules, variable types, arithmetic, and basic I/O."),
                    ("Phase 2: Iteration, Loops & List Comprehensions", "Master for/while loops, range(), and iterating over sequences."),
                    ("Phase 3: Functions, Modules & Scope", "Write reusable modular functions, handle arguments, and import standard modules."),
                    ("Phase 4: Dictionaries, Sets & File Handling", "Store key-value data, work with JSON files, and read/write text files."),
                    ("Phase 5: Object-Oriented Python Core", "Build domain models using classes, __init__, self, and instance methods."),
                    ("Phase 6: Relational Databases & SQL Essentials", "Create tables, execute queries, and connect Python to SQLite/PostgreSQL."),
                    ("Phase 7: FastAPI Web Framework Basics", "Build REST endpoints with FastAPI, path parameters, and JSON payloads."),
                    ("Phase 8: Connecting FastAPI to Databases with SQLAlchemy", "Model database tables with SQLAlchemy ORM and perform CRUD operations."),
                    ("Phase 9: Guided Capstone Backend Project", "Deliver a polished, tested, recruiter-ready REST API with complete docs."),
                ]
                phase_raw = []
                for p_idx, (p_title, p_goal) in enumerate(phase_defs[:expected_phase_count], start=1):
                    curric = PYTHON_PATTERN_2_CURRICULUM.get(p_idx)
                    clean_phase_title = p_title.split(":")[1].strip() if ":" in p_title else p_title
                    if curric:
                        phase_raw.append((
                            p_title,
                            p_goal,
                            [
                                (
                                    f"{clean_phase_title} - Core Concepts & Syntax",
                                    f"Guided conceptual walkthrough and syntax foundations for {p_title}.",
                                    "learn",
                                    curric["concepts"],
                                    curric["tasks"],
                                    curric["check"],
                                    curric["theory_q"],
                                    curric["theory_a"],
                                    None,
                                ),
                                (
                                    f"{clean_phase_title} - Hands-on Practice",
                                    f"Write working code drills with step-by-step guidance for {p_title}.",
                                    "practice",
                                    curric["concepts"][1:4],
                                    curric["tasks"],
                                    curric["check"],
                                    None,
                                    None,
                                    curric["coding_prob"],
                                ),
                                (
                                    f"{clean_phase_title} - Review & Checkpoint Prep",
                                    f"Consolidate learning in preparation for Checkpoint {p_idx} evaluation.",
                                    "project" if p_idx in (4, 7, 9) else "practice",
                                    curric["concepts"][:3],
                                    ["Solve review challenge problem", f"Review Checkpoint {p_idx} syllabus topics"],
                                    f"Ready for 20-day Checkpoint {p_idx} assessment",
                                    None,
                                    None,
                                    f"Milestone Review: Solve comprehensive drill covering {', '.join(curric['concepts'][:2])}.",
                                ),
                            ],
                        ))
                    else:
                        phase_raw.append((
                            p_title,
                            p_goal,
                            [
                                (f"{clean_phase_title} - Step-by-Step Concepts", f"Guided explanation of core fundamentals for {p_title}.", "learn", ["Syntax & Semantics", "Standard Libraries", "Error Debugging Guides"], ["Complete guided coding drill", "Work through 2 beginner exercises"], f"Concept comprehension verified for Phase {p_idx}"),
                                (f"{clean_phase_title} - Hands-on Practice", f"Write working code drills with step-by-step guidance for {p_title}.", "practice", ["Hands-on syntax drills", "Step-by-step error fixing", "Code commenting standards"], ["Implement practical exercise", "Verify edge case handling"], "Practice drill runs cleanly without errors"),
                                (f"{clean_phase_title} - Review & Checkpoint Prep", f"Consolidate learning in preparation for Checkpoint {p_idx} evaluation.", "project" if p_idx in (4, 7, 9) else "practice", ["Knowledge review", "Sample questions walkthrough", "Checkpoint syllabus prep"], ["Solve review challenge problem", f"Review Checkpoint {p_idx} syllabus topics"], f"Ready for 20-day Checkpoint {p_idx} assessment"),
                            ],
                        ))

    # ------------------ FULL STACK WEB CURRICULA (Default fallback) ------------------
    else:
        if roadmap_pattern == "pattern_1":
            if duration_months == 3:
                phase_raw = [
                    ("Phase 1: Advanced TypeScript & React 18 / Next.js Architecture", "Master strict typing, custom hooks, React Server Components, and server actions.",
                     [("Advanced TypeScript Generics & Contracts", "Implement type-safe interfaces, discriminated unions, and API contracts.", "learn", ["TypeScript Generics and Utility Types (Pick, Omit, Partial)", "Discriminated Unions for state modeling", "zod schema validation and type inference"], ["Define strictly typed API response contracts with Zod", "Create generic hook for API data fetching"], "TypeScript compiler emits zero type errors with strict mode"),
                      ("Next.js 14 App Router & Server Components", "Build hybrid applications leveraging React Server Components and Server Actions.", "practice", ["App router folder hierarchy and layouts", "Server vs Client Component boundaries ('use client')", "Server Actions for form submissions without API routes"], ["Build product listing page using Server Components", "Implement cart mutation using Next.js Server Action"], "Server Component streams data with zero client JS overhead"),
                      ("Advanced State Management with TanStack Query", "Manage server state with caching, background revalidation, and optimistic updates.", "practice", ["useQuery and useMutation hooks", "Cache keys and query invalidation", "Optimistic UI updates for instant feedback"], ["Wire TanStack Query to dynamic feed", "Implement optimistic like/upvote button"], "UI updates immediately and rolls back cleanly on error")]),
                    ("Phase 2: Scalable Backend API & Database Persistence", "Design RESTful backend endpoints with Prisma ORM and PostgreSQL.",
                     [("Next.js API Route Handlers & Middleware", "Expose secure REST endpoints with request validation and rate limiting.", "learn", ["Next.js route.ts handlers (GET, POST, PATCH, DELETE)", "NextRequest and NextResponse helpers", "Middleware for auth token verification"], ["Build CRUD route handlers for primary domain resource", "Add middleware verifying authorization header"], "API route handlers return standardized JSON responses"),
                      ("Relational Data Modeling with Prisma ORM", "Model database schemas, relations, and execute transactional queries.", "practice", ["schema.prisma model definitions and relations", "prisma.user.findMany with relations and pagination", "Database migrations with prisma migrate dev"], ["Create multi-table schema with one-to-many relations", "Run migration and seed initial data"], "Prisma client generates types and queries execute cleanly"),
                      ("Database Indexing & Query Optimization", "Optimize SQL query plans and prevent connection pool exhaustion.", "practice", ["PostgreSQL indexes on foreign keys and search fields", "Prisma connection pool configuration", "Database transactions ($transaction API)"], ["Add composite indexes for search queries", "Execute atomic multi-step balance transfer in transaction"], "Database transaction commits atomically without race conditions")]),
                    ("Phase 3: Authentication, Security & Real-Time Sync", "Implement secure NextAuth/JWT authentication, RBAC, and WebSocket sync.",
                     [("NextAuth.js & JWT Authentication", "Implement secure authentication with session management and protected routes.", "learn", ["NextAuth credentials and OAuth providers", "JWT callbacks and session token enrichment", "Protecting server and client routes"], ["Configure NextAuth with email/password credentials", "Protect dashboard route with auth redirect"], "Unauthenticated users are redirected to login page"),
                      ("Real-Time Communication with WebSockets", "Enable instant bidirectional updates between clients and server.", "practice", ["WebSocket / Socket.io server and client setup", "Subscribing to real-time event rooms", "Handling connection drops and reconnection"], ["Build real-time notification toaster", "Broadcast event to all connected room clients"], "Client receives broadcasted event in under 50ms"),
                      ("End-to-End Testing with Playwright", "Write automated browser tests verifying critical user conversion flows.", "practice", ["Playwright test configuration and fixtures", "Page object model design pattern", "Testing authentication and form submission"], ["Write 5 end-to-end tests for checkout flow", "Run tests across Chromium, Firefox, and WebKit"], "All Playwright browser tests pass in CI")]),
                    ("Phase 4: Full-Stack Containerization & Capstone Launch", "Deploy a production-grade full-stack SaaS application with Docker and CI/CD.",
                     [("Docker Containerization for Full-Stack Apps", "Package frontend and backend into optimized production Docker containers.", "project", ["Dockerfile multi-stage build with standalone Next.js", "docker-compose with PostgreSQL and Redis", "Optimizing image size below 150MB"], ["Write production Dockerfile for Next.js application", "Spin up full stack with docker-compose up"], "Application runs reproducibly in container"),
                      ("Performance Tuning & Core Web Vitals", "Optimize lighthouse scores, image loading, and bundle sizes.", "practice", ["next/image and font optimization", "Dynamic imports and code splitting", "Core Web Vitals (LCP, FID, CLS) optimization"], ["Audit app using Google Lighthouse", "Achieve >= 90 Lighthouse performance score"], "Lighthouse audit achieves score >= 90"),
                      ("Capstone Portfolio Delivery", "Deliver complete production full-stack project with docs and demo.", "project", ["Clean GitHub repository with architectural README", "Live deployment URL (Vercel / Railway)", "Recruiter walkthrough video demo"], ["Publish live full-stack demo", "Write comprehensive project README"], "Repository includes clear architecture and setup guide")]),
                ]
            else:
                phase_defs = [
                    ("Phase 1: Advanced TypeScript & Modern React Architecture", "Master strict typing, generics, event loops, custom hooks, and Zod validation."),
                    ("Phase 2: Next.js 15 App Router & React Server Components", "Build streaming SSR web apps with layout trees, server actions, and client boundaries."),
                    ("Phase 3: Server State Management & TanStack Query", "Manage server state, cache invalidation, and optimistic UI updates with TanStack Query."),
                    ("Phase 4: Relational Database Architecture & Prisma ORM", "Design schemas, manage migrations, and execute transactions with PostgreSQL and Prisma."),
                    ("Phase 5: Secure Web APIs & Identity Management", "Implement NextAuth, JWT session security, CSRF defense, and rate limiting."),
                    ("Phase 6: Real-Time WebSockets & Async Events", "Build real-time collaborative interfaces and async background events with Redis Pub/Sub."),
                    ("Phase 7: End-to-End Testing & CI/CD Automation", "Automate testing with Playwright, Vitest, and GitHub Actions workflows."),
                    ("Phase 8: Docker Containerization & Cloud Infrastructure", "Package frontend and backend into optimized Docker containers with multi-stage builds."),
                    ("Phase 9: Enterprise SaaS Capstone & Production Launch", "Deploy a complete SaaS platform with cloud hosting, OpenAPI docs, and live demo."),
                ]
                phase_raw = []
                for p_idx, (p_title, p_goal) in enumerate(phase_defs[:expected_phase_count], start=1):
                    phase_raw.append((
                        p_title,
                        p_goal,
                        [
                            (f"{p_title.split(':')[1].strip()} - Core Mastery", f"Master advanced production concepts required for {p_title}.", "learn", [f"Full Stack Architecture Module {p_idx}", "Production Design Standards", "Performance Tuning"], [f"Implement hands-on drill for Phase {p_idx}", "Solve 2 challenge exercises"], f"Phase {p_idx} self-check criteria verified"),
                            (f"{p_title.split(':')[1].strip()} - Practical Implementation", f"Build working modules and test coverage for {p_title}.", "practice", ["Implementation patterns", "Error handling & validation", "Edge case coverage"], ["Code end-to-end module", "Write automated unit tests"], "Unit test coverage validates correctness"),
                            (f"{p_title.split(':')[1].strip()} - Integration & Checkpoint Prep", f"Integrate components in preparation for Checkpoint {p_idx} assessment.", "project" if p_idx in (4, 7, 9) else "practice", ["Integration verification", "Performance benchmark", "Code review standards"], ["Run integration test suite", f"Verify Checkpoint {p_idx} syllabus concepts"], f"Ready for 20-day Checkpoint {p_idx} assessment"),
                        ]
                    ))
        else:  # Full Stack Pattern 2 (Foundation Builder Track: Basic -> Intermediate -> Advanced, up to 12 phases)
            if duration_months == 3:
                phase_raw = [
                    ("Phase 1: Web Foundations: HTML5, CSS3 & Responsive Design", "Master semantic HTML tags, CSS Flexbox/Grid, and build mobile-responsive web pages.",
                     [("Semantic HTML5 & Page Structure", "Structure accessible web pages using modern HTML5 semantic elements.", "learn", ["Semantic tags (<header>, <nav>, <main>, <section>, <footer>)", "HTML forms, inputs, labels, and validation attributes", "Browser DevTools DOM inspection"], ["Build a semantic portfolio landing page layout", "Create a contact form with input validation"], "HTML validates cleanly with zero structural errors"),
                      ("CSS Styling, Box Model & Typography", "Style web pages with colors, fonts, margins, padding, and borders.", "practice", ["CSS selectors and specificity", "The Box Model (content, padding, border, margin)", "Typography and Google Fonts integration"], ["Style landing page with modern typography and card containers", "Fix box-sizing padding overflow issues"], "Cards display with consistent spacing and aligned content"),
                      ("Responsive Layouts with Flexbox & Media Queries", "Make layouts adapt fluidly across mobile, tablet, and desktop screens.", "practice", ["CSS Flexbox (flex-direction, justify-content, align-items)", "Responsive media queries (@media screen and max-width)", "Mobile-first responsive design habits"], ["Build responsive navigation bar with mobile toggle", "Create 3-column responsive card grid"], "Layout displays cleanly on mobile (375px) and desktop (1200px)")]),
                    ("Phase 2: JavaScript Essentials & DOM Manipulation", "Add dynamic interactivity to web pages using JavaScript and the DOM API.",
                     [("JavaScript Variables, Functions & Logic", "Learn JavaScript programming fundamentals, conditionals, and functions.", "learn", ["let, const, and basic data types", "if-else logic and comparison operators", "Function declarations and arrow functions"], ["Write JavaScript functions calculating cart totals", "Validate form input fields using JavaScript"], "Functions execute and return correct mathematical results"),
                      ("DOM Manipulation & Event Listeners", "Select elements, respond to click events, and modify page content dynamically.", "practice", ["document.querySelector and querySelectorAll", "addEventListener for clicks, inputs, and submits", "Modifying textContent, innerHTML, and classList"], ["Build an interactive counter and dark mode toggle", "Create dynamic modal dialog that opens and closes"], "Modal opens on button click and closes on escape key"),
                      ("Asynchronous JavaScript & Fetch API", "Fetch JSON data from external APIs and render it on the page.", "practice", ["Promises and async/await syntax", "fetch() GET and POST requests", "Handling loading states and network errors"], ["Fetch data from public JSON API and display cards", "Show friendly error message if API fails"], "Data cards render dynamically after API response")]),
                    ("Phase 3: React Fundamentals & Component Architecture", "Build modern user interfaces using React components, props, and state.",
                     [("React Components, JSX & Props", "Decompose UI into reusable, composable React components.", "learn", ["Vite React project setup", "JSX syntax and expression embedding", "Passing data to child components via props"], ["Create reusable Button, Card, and Navbar components", "Render list of products by mapping over array"], "Components render cleanly with props passed from parent"),
                      ("State Management with useState", "Manage dynamic component state and user interactions in React.", "practice", ["useState hook for local state", "Handling form inputs with controlled components", "Conditional rendering (&&, ternary)"], ["Build interactive task list with add and delete buttons", "Create search filter input that filters items live"], "Task items add and remove without page reload"),
                      ("Side Effects with useEffect & API Fetching", "Fetch remote data on component mount and handle loading states.", "practice", ["useEffect hook and dependency array rules", "Fetching API data inside useEffect", "Displaying loading spinners and error alerts"], ["Fetch and display live data inside React component", "Handle loading and empty states cleanly"], "Component renders loading spinner while fetching data")]),
                    ("Phase 4: Guided Full-Stack Capstone & Deployment", "Assemble a full-stack CRUD application, style with Tailwind CSS, and deploy live.",
                     [("Styling with Tailwind CSS", "Apply utility-first CSS classes for clean, modern interface styling.", "practice", ["Tailwind CSS utility classes (flex, grid, p-4, text-lg)", "Hover, focus, and active interactive states", "Responsive utility prefixes (sm:, md:, lg:)"], ["Style full application using Tailwind CSS", "Ensure polished mobile and desktop responsive views"], "UI looks modern, clean, and consistent across all screens"),
                      ("Guided Full-Stack Capstone Project Build", "Build a complete Student Course Enrollment or Resource Booking portal.", "project", ["Connecting React frontend to backend API", "CRUD forms (Create, Read, Update, Delete records)", "Toast notifications for success and error messages"], ["Build complete CRUD workflows for resource management", "Implement search, filter, and sorting controls"], "Complete CRUD workflow verified end-to-end"),
                      ("Deployment & Portfolio Documentation", "Deploy application live to Vercel/Netlify and publish GitHub repository.", "project", ["Deploying frontend to Vercel with environment variables", "Writing an outstanding recruiter README.md", "Publishing clean GitHub repository"], ["Deploy application live on Vercel", "Write comprehensive project README with screenshots"], "Repository includes clear architecture and setup guide")]),
                ]
            else:
                phase_defs = [
                    ("Phase 1: HTML5 Semantic Markup & Accessible Web Structure", "Learn semantic markup, document outlines, accessible forms, and browser DevTools."),
                    ("Phase 2: CSS3 Box Model, Styling & Modern Typography", "Master margin/padding, border models, CSS units, colors, and Google Fonts."),
                    ("Phase 3: Flexbox, Grid & Mobile-First Responsive Design", "Build responsive layouts adapting cleanly from mobile (375px) to desktop (1440px)."),
                    ("Phase 4: JavaScript Core Programming & Control Flow", "Master let/const, primitives, conditionals, for/while loops, and debugging drills."),
                    ("Phase 5: DOM Events & Dynamic Page Interactivity", "Select elements, listen to user input/clicks, and update interface elements dynamically."),
                    ("Phase 6: Asynchronous JavaScript, Promises & Fetch API", "Fetch JSON from remote endpoints, handle async/await, and display loading states."),
                    ("Phase 7: React Components, JSX & Modular Architecture", "Build reusable interface components with Vite, pass data using props, and render lists."),
                    ("Phase 8: React State Management & Controlled Forms", "Manage component state with useState and build multi-step interactive forms."),
                    ("Phase 9: React Hooks, Side Effects & API Integration", "Execute data fetching with useEffect, build custom hooks, and handle errors."),
                    ("Phase 10: Backend APIs with Node.js/Express & Prisma ORM", "Expose REST endpoints, validate JSON payloads, and connect to PostgreSQL."),
                    ("Phase 11: Web Security, JWT Authentication & Caching", "Implement user authentication with JWT, protected routes, and Redis caching."),
                    ("Phase 12: Docker Packaging, Playwright Testing & SaaS Capstone", "Write Playwright E2E tests, package into Docker, and deploy live SaaS capstone."),
                ]
                phase_raw = []
                for p_idx, (p_title, p_goal) in enumerate(phase_defs[:expected_phase_count], start=1):
                    phase_raw.append((
                        p_title,
                        p_goal,
                        [
                            (f"{p_title.split(':')[1].strip()} - Step-by-Step Concepts", f"Guided explanation of core web fundamentals for {p_title}.", "learn", [f"Web Development Topic {p_idx}", "Syntax Scaffolding", "Common Pitfalls & Fixes"], [f"Complete guided coding drill for Phase {p_idx}", "Work through 2 beginner exercises"], f"Concept comprehension verified for Phase {p_idx}"),
                            (f"{p_title.split(':')[1].strip()} - Hands-on Practice", f"Write working code drills with step-by-step guidance for {p_title}.", "practice", ["Hands-on syntax drills", "Step-by-step error fixing", "Code commenting standards"], ["Implement practical exercise", "Verify edge case handling"], "Practice drill runs cleanly without errors"),
                            (f"{p_title.split(':')[1].strip()} - Review & Checkpoint Prep", f"Consolidate learning in preparation for Checkpoint {p_idx} evaluation.", "project" if p_idx in (4, 8, 12) else "practice", ["Knowledge review", "Sample questions walkthrough", "Checkpoint syllabus prep"], ["Solve review challenge problem", f"Review Checkpoint {p_idx} syllabus topics"], f"Ready for 20-day Checkpoint {p_idx} assessment"),
                        ]
                    ))

    # Assemble phases with calculated weeks
    for p_idx, (p_title, p_goal, p_steps_raw) in enumerate(phase_raw, start=1):
        # Calculate proportional weeks for this phase
        start_w = max(1, round((p_idx - 1) * (total_weeks / len(phase_raw))) + 1)
        end_w = max(start_w, round(p_idx * (total_weeks / len(phase_raw))))
        p_weeks = list(range(start_w, end_w + 1)) if end_w >= start_w else [start_w]

        steps: list[RoadmapStep] = []
        for step_raw in p_steps_raw:
            s_title = step_raw[0]
            s_desc = step_raw[1]
            s_type = step_raw[2]
            s_topics = step_raw[3]
            s_tasks = step_raw[4]
            s_check = step_raw[5]
            s_theory_q = step_raw[6] if len(step_raw) > 6 else None
            s_theory_a = step_raw[7] if len(step_raw) > 7 else None
            s_coding_p = step_raw[8] if len(step_raw) > 8 else None
            steps.append(
                _make_step(
                    s_title,
                    s_desc,
                    s_type,
                    s_topics,
                    s_tasks,
                    s_check,
                    theory_q=s_theory_q,
                    theory_a=s_theory_a,
                    coding_prob=s_coding_p,
                )
            )

        phases.append(
            RoadmapPhase(
                name=p_title,
                goal=p_goal,
                weeks=p_weeks,
                steps=steps,
            )
        )

    # Calculate Checkpoint Schedule
    start_now = datetime.now(timezone.utc)
    schedule = _build_checkpoint_schedule(phases, duration_months, start_now)

    roadmap_summary = (
        f"A personalized {duration_months}-Month ({total_weeks}-week) engineering roadmap tailored to your "
        f"{target_role} track under {pattern_name}. Calibrated to your diagnostic starting level "
        f"({starting_level.replace('_', ' ').capitalize()}) and organized into {len(phases)} sequential phases "
        f"mapping directly to 20-day checkpoint assessments."
    )

    roadmap = Roadmap(
        summary=roadmap_summary,
        total_weeks=total_weeks,
        phases=phases,
    )

    # 4. Tailored Resume-Worthy Projects
    if is_outline_domain:
        projects = _build_domain_projects(domain_key)  # type: ignore[arg-type]
    elif is_data:
        if roadmap_pattern == "pattern_1":
            projects = ProjectSuggestions(
                projects=[
                    ProjectIdea(
                        title="Student Cohort Retention & Academic Risk Engine",
                        problem_statement="Analyzes longitudinal student interaction logs to detect attrition patterns and predict academic intervention needs.",
                        real_world_use_case="University academic advisory early-warning and student retention platform.",
                        required_skills=["Python", "SQL Window Functions", "Pandas", "Streamlit", "Statistical Testing"],
                        suggested_stack=["Python", "Pandas", "PostgreSQL", "Streamlit", "Plotly"],
                        key_features=["Cohort retention curves", "Multi-segment filtering", "Automated executive summary export"],
                        milestones=["SQL data warehousing schema", "EDA and statistical correlation notebook", "Interactive Streamlit dashboard"],
                        why_resume_worthy="Demonstrates complete analytical lifecycle from raw relational warehousing to actionable stakeholder recommendations.",
                    ),
                    ProjectIdea(
                        title="Supply Chain Demand Forecaster & Inventory Optimizer",
                        problem_statement="Projects 30-day inventory demand spikes and generates automated replenishment alerts across fulfillment hubs.",
                        real_world_use_case="E-commerce logistics inventory forecasting and stockout prevention.",
                        required_skills=["Time Series Analysis", "Pandas", "Statsmodels", "FastAPI"],
                        suggested_stack=["Python", "Statsmodels", "FastAPI", "PostgreSQL"],
                        key_features=["Moving average and exponential smoothing models", "Seasonal decomposition", "Alert thresholds"],
                        milestones=["Data ingestion pipeline", "Model cross-validation", "Restocking recommendation API"],
                        why_resume_worthy="Proves business-oriented predictive modeling and quantitative forecasting rigor on non-trivial datasets.",
                    ),
                    ProjectIdea(
                        title="E-Commerce Multi-Channel Revenue & Churn Intelligence",
                        problem_statement="Aggregates omni-channel customer purchase patterns to compute customer lifetime value (LTV) and churn hazard.",
                        real_world_use_case="Retail executive decision-support analytics and cohort monetization.",
                        required_skills=["Advanced SQL", "NumPy", "Matplotlib", "Plotly Dash"],
                        suggested_stack=["Python", "DuckDB", "Plotly Dash", "SQL"],
                        key_features=["RFM segmentation matrix", "Churn hazard scoring", "Interactive funnel visualization"],
                        milestones=["Warehouse transformation scripts", "Segmentation scoring algorithm", "Executive dashboard tabs"],
                        why_resume_worthy="Shows executive-ready visualization and revenue attribution analysis without tutorial clones.",
                    ),
                ]
            )
        else:
            projects = ProjectSuggestions(
                projects=[
                    ProjectIdea(
                        title="Campus Store Sales Analytics & Inventory Dashboard",
                        problem_statement="Tracks daily retail sales, top-selling items, and stock replenishment trends across campus store departments.",
                        real_world_use_case="College bookstore and campus merchandise inventory management.",
                        required_skills=["SQL Queries", "Pandas", "Matplotlib", "Data Cleaning"],
                        suggested_stack=["Python", "Pandas", "SQLite", "Matplotlib"],
                        key_features=["Daily and monthly revenue summaries", "Top 10 bestselling items report", "Low-stock alert thresholds"],
                        milestones=["Database table creation and data cleaning", "Summary query execution", "Visual chart generation"],
                        why_resume_worthy="Demonstrates core competence in data cleaning, SQL reporting, and business chart presentation.",
                    ),
                    ProjectIdea(
                        title="Student Course Feedback & Rating Analyzer",
                        problem_statement="Analyzes end-of-semester student survey responses to calculate satisfaction ratings and identify course improvement areas.",
                        real_world_use_case="College academic quality assurance and curriculum review.",
                        required_skills=["Python", "Pandas", "Data Cleaning", "Seaborn"],
                        suggested_stack=["Python", "Pandas", "Seaborn", "Jupyter"],
                        key_features=["Rating distributions by department", "Missing response handling", "Summary comparison bar charts"],
                        milestones=["Survey data cleaning and formatting", "Rating calculation and outlier removal", "Insightful summary report"],
                        why_resume_worthy="Shows ability to handle survey data hygiene and produce structured, readable reports for stakeholders.",
                    ),
                    ProjectIdea(
                        title="Personal Expense & Budget Analysis Tool",
                        problem_statement="Parses personal bank statement CSV files to categorize monthly expenses and highlight budget overspending.",
                        real_world_use_case="Personal finance tracking and expense categorization.",
                        required_skills=["Python", "CSV File Handling", "Pandas", "Matplotlib"],
                        suggested_stack=["Python", "Pandas", "Matplotlib"],
                        key_features=["Automated expense categorization", "Monthly budget vs actual comparison", "Visual spending breakdown pie/bar charts"],
                        milestones=["CSV parsing and transaction categorization", "Monthly aggregations", "Visual expense breakdown report"],
                        why_resume_worthy="Proves practical data wrangling skills, file parsing competence, and clear data visualization.",
                    ),
                ]
            )
    else:
        if roadmap_pattern == "pattern_1":
            projects = ProjectSuggestions(
                projects=[
                    ProjectIdea(
                        title=f"{target_role} High-Concurrency Campus Resource Engine",
                        problem_statement="Automates multi-department equipment reservation, scheduling conflict resolution, and concurrent audit logging.",
                        real_world_use_case="University laboratories and shared high-value equipment borrowing management.",
                        required_skills=[target_role, "PostgreSQL", "REST APIs", "JWT Auth", "Redis"],
                        suggested_stack=["Python/FastAPI or Java/Spring Boot", "PostgreSQL", "Docker", "Tailwind CSS"],
                        key_features=["Role-based approval workflows", "Conflict detection algorithms", "Audit logs export"],
                        milestones=["Schema design & migrations", "Authenticated REST APIs", "Frontend portal integration"],
                        why_resume_worthy="Demonstrates complete data integrity, relational modeling, and secure multi-tenant access.",
                    ),
                    ProjectIdea(
                        title="Distributed Background Job & Notification Service",
                        problem_statement="Processes queued computational tasks asynchronously with automatic retries, dead-letter queues, and worker heartbeats.",
                        real_world_use_case="High-volume asynchronous notifications and batch report generation.",
                        required_skills=[target_role, "Async Workers", "Redis / Queues", "Unit Testing"],
                        suggested_stack=[target_role, "Redis", "Docker Compose", "Prometheus"],
                        key_features=["Task retry with exponential backoff", "Worker heartbeat telemetry", "Dead-letter queue inspection"],
                        milestones=["Queue consumer loop", "Retry failure handler", "Telemetry metrics endpoint"],
                        why_resume_worthy="Shows recruiters you understand distributed reliability, concurrency, and async architecture.",
                    ),
                    ProjectIdea(
                        title="Production Telemetry & Error Audit Platform",
                        problem_statement="Aggregates application error logs, groups common tracebacks, and provides real-time alerting without leaking sensitive data.",
                        real_world_use_case="Observability and error tracking platform for development teams.",
                        required_skills=[target_role, "API Design", "Data Aggregation", "Frontend Charts"],
                        suggested_stack=[target_role, "PostgreSQL", "Next.js", "Docker"],
                        key_features=["Sanitized log ingestion API", "Real-time error rate visualization", "Webhook notifications"],
                        milestones=["Ingestion endpoint with token auth", "Aggregation queries with window functions", "Interactive dashboard UI"],
                        why_resume_worthy="Highlights your focus on security, observability, and full production software lifecycle.",
                    ),
                ]
            )
        else:
            projects = ProjectSuggestions(
                projects=[
                    ProjectIdea(
                        title=f"{target_role} Student Study Group & Mentorship Booking Portal",
                        problem_statement="Allows students to find peer mentors, browse study groups, and book meeting time slots with calendar confirmation.",
                        real_world_use_case="University peer tutoring and collaborative student study management.",
                        required_skills=[target_role, "SQL Databases", "REST APIs", "Form Validation"],
                        suggested_stack=["FastAPI / Spring Boot / Node.js", "SQLite / PostgreSQL", "HTML/CSS/JS or React"],
                        key_features=["Slot availability checking", "Booking request and cancellation workflows", "Student profile management"],
                        milestones=["Database table schemas and CRUD routes", "Input validation and error handling", "Clean user interface"],
                        why_resume_worthy="Demonstrates solid full-stack CRUD fundamentals, relational database relationships, and clean code organization.",
                    ),
                    ProjectIdea(
                        title="Campus Lost & Found Item Tracking Service",
                        problem_statement="Provides a centralized directory where students report lost and found items with photo descriptions and status updates.",
                        real_world_use_case="Campus security and administrative item recovery desk.",
                        required_skills=[target_role, "REST APIs", "Database Storage", "Search Filtering"],
                        suggested_stack=[target_role, "SQLite / PostgreSQL", "Postman / Frontend UI"],
                        key_features=["Item reporting with category tagging", "Search by keyword and date range", "Resolved item verification workflow"],
                        milestones=["Data model creation and sample records", "Search and filter API routes", "Automated Pytest/JUnit test suite"],
                        why_resume_worthy="Shows recruiters you can design clean RESTful routes, implement search filtering, and write automated tests.",
                    ),
                    ProjectIdea(
                        title="Personal Course Task & Deadline Tracker",
                        problem_statement="Helps college students organize assignments, track completion milestones, and receive deadline warning indicators.",
                        real_world_use_case="Student productivity and semester deadline management.",
                        required_skills=[target_role, "CRUD Operations", "Data Validation", "Unit Testing"],
                        suggested_stack=[target_role, "Relational Database", "Tailwind CSS / HTML"],
                        key_features=["Task categorization by course subject", "Priority indicators (High/Medium/Low)", "Due-date sorting and status toggling"],
                        milestones=["Schema design with foreign keys", "API route implementation with error handling", "Comprehensive README documentation"],
                        why_resume_worthy="Highlights your ability to deliver a complete, bug-free application with clean documentation from scratch.",
                    ),
                ]
            )

    return PlanResult(
        roles_analysis=roles_analysis,
        skill_gaps=skill_gaps,
        roadmap=roadmap,
        projects=projects,
        duration_months=duration_months,
        roadmap_pattern=roadmap_pattern,
        starting_level=starting_level,
        checkpoint_schedule=schedule,
    )
