"""OpportunityAI Expandable Career Domain Registry.

Decouples technical career domain modeling from raw database tables, enabling the platform
to discover, catalog, and support future domains without database migrations or unauthored
curriculum dependencies.

Domain Status Lifecycle:
- ACTIVE: Fully authored curriculum in DB; enrollable; diagnostic and lessons available.
- AUTHORING_ONLY / COMING_SOON: legacy lifecycle states retained for compatibility; no configured domain currently uses them.
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any


class DomainStatus(str, Enum):
    ACTIVE = "ACTIVE"
    COMING_SOON = "COMING_SOON"
    AUTHORING_ONLY = "AUTHORING_ONLY"


@dataclass(frozen=True)
class DomainRegistryEntry:
    id: int
    name: str
    slug: str
    category: str  # software_engineering | data_ai | design_product
    status: DomainStatus
    description: str
    is_enrollable: bool
    curriculum_ready: bool
    suggested_competencies: list[str] = field(default_factory=list)


# Registry Catalog: Preserved Existing Domains (IDs 1-5) + Proposed Future Domains (IDs 6-10)
DOMAIN_REGISTRY: dict[int, DomainRegistryEntry] = {
    # -------------------------------------------------------------------------
    # 1. PRESERVED EXISTING DOMAINS (Database Curricula Verified Active)
    # -------------------------------------------------------------------------
    1: DomainRegistryEntry(
        id=1,
        name="Java Developer",
        slug="java-developer",
        category="software_engineering",
        status=DomainStatus.ACTIVE,
        description="Core Java, OOP principles, collections, JVM concurrency, and Spring Boot enterprise architectures.",
        is_enrollable=True,
        curriculum_ready=True,
        suggested_competencies=[
            "Java Syntax & JVM Memory",
            "OOP & Encapsulation",
            "Collections Framework",
            "Concurrency & Thread Safety",
            "Spring Boot REST APIs",
            "JPA / Hibernate Persistence",
            "Unit Testing with JUnit",
        ],
    ),
    2: DomainRegistryEntry(
        id=2,
        name="Python Developer",
        slug="python-developer",
        category="software_engineering",
        status=DomainStatus.ACTIVE,
        description="Modern Python 3, object models, asynchronous programming, FastAPI backends, and database persistence.",
        is_enrollable=True,
        curriculum_ready=True,
        suggested_competencies=[
            "Python Core Data Models",
            "Functions & Closures",
            "Comprehensions & Generators",
            "Asyncio & Concurrency",
            "FastAPI & Pydantic REST APIs",
            "SQLAlchemy ORM",
            "Testing with Pytest",
        ],
    ),
    3: DomainRegistryEntry(
        id=3,
        name="Full Stack Web Developer",
        slug="full-stack-web-developer",
        category="software_engineering",
        status=DomainStatus.ACTIVE,
        description="Modern frontend engineering with React/Next.js, Node.js and Python backend APIs, and end-to-end relational databases.",
        is_enrollable=True,
        curriculum_ready=True,
        suggested_competencies=[
            "HTML5, CSS & Responsive Design",
            "JavaScript ESNext & TypeScript",
            "React Component Architecture",
            "State Management & Hooks",
            "Next.js App Router",
            "REST & GraphQL APIs",
            "SQL & Relational Schema Design",
        ],
    ),
    4: DomainRegistryEntry(
        id=4,
        name="Data Analyst",
        slug="data-analyst",
        category="data_ai",
        status=DomainStatus.ACTIVE,
        description="Data querying with advanced SQL, exploratory data analysis using Pandas, statistical inference, and visual storytelling.",
        is_enrollable=True,
        curriculum_ready=True,
        suggested_competencies=[
            "Relational Database Querying & SQL Joins",
            "Data Aggregation & Window Functions",
            "Python Pandas & NumPy",
            "Exploratory Data Analysis (EDA)",
            "Data Visualization & Dashboards",
            "Applied Statistics & Hypothesis Testing",
        ],
    ),
    5: DomainRegistryEntry(
        id=5,
        name="Forward Deployed Engineer",
        slug="forward-deployed-engineer",
        category="software_engineering",
        status=DomainStatus.ACTIVE,
        description="Client-facing technical solutions, distributed integrations, production reliability, and high-velocity prototyping.",
        is_enrollable=True,
        curriculum_ready=True,
        suggested_competencies=[
            "Systems Architecture & Integration",
            "Cloud Deployment & Infrastructure",
            "Enterprise Security & Auth",
            "Production Telemetry & Observability",
            "Client Technical Solution Design",
        ],
    ),
    # -------------------------------------------------------------------------
    # 2. PROPOSED FUTURE DOMAINS (Architecture-Ready, Non-Enrollable)
    # -------------------------------------------------------------------------
    6: DomainRegistryEntry(
        id=6,
        name="Backend Developer",
        slug="backend-developer",
        category="software_engineering",
        status=DomainStatus.ACTIVE,
        description="Microservice architectures, message queues, distributed caching, containerized deployments, and robust API design.",
        is_enrollable=True,
        curriculum_ready=True,
        suggested_competencies=[
            "Advanced API Design & OpenAPI",
            "Distributed Systems Architecture",
            "Caching with Redis & Memcached",
            "Message Brokers (Kafka / RabbitMQ)",
            "Container Orchestration & Docker",
            "Database Indexing & Query Tuning",
            "High-Throughput Concurrency",
        ],
    ),
    7: DomainRegistryEntry(
        id=7,
        name="Data Scientist",
        slug="data-scientist",
        category="data_ai",
        status=DomainStatus.ACTIVE,
        description="Predictive modeling, machine learning workflows, feature engineering, and statistical experimentation.",
        is_enrollable=True,
        curriculum_ready=True,
        suggested_competencies=[
            "Linear Algebra & Multivariate Calculus",
            "Statistical Inference & Probability",
            "Feature Engineering & Cleansing",
            "Supervised & Unsupervised ML",
            "Scikit-Learn Workflows",
            "Model Evaluation & Cross-Validation",
            "Data Storytelling & Executive Reporting",
        ],
    ),
    8: DomainRegistryEntry(
        id=8,
        name="AI / Machine Learning Engineer",
        slug="ai-ml-engineer",
        category="data_ai",
        status=DomainStatus.ACTIVE,
        description="Deep learning architectures, LLM fine-tuning, retrieval-augmented generation (RAG), and production model serving.",
        is_enrollable=True,
        curriculum_ready=True,
        suggested_competencies=[
            "Neural Network Architectures (CNN/RNN/Transformer)",
            "PyTorch / TensorFlow Frameworks",
            "LLM Fine-Tuning & Prompt Engineering",
            "Vector Databases & RAG Pipelines",
            "Model Quantization & Optimization",
            "MLOps & CI/CD for Models",
            "Scalable Model Serving (Triton / TorchServe)",
        ],
    ),
    9: DomainRegistryEntry(
        id=9,
        name="Data Engineer",
        slug="data-engineer",
        category="data_ai",
        status=DomainStatus.ACTIVE,
        description="Large-scale ETL/ELT pipelines, streaming data processing, data warehousing, and modern data stack architectures.",
        is_enrollable=True,
        curriculum_ready=True,
        suggested_competencies=[
            "Batch & Stream Processing (Spark / Flink)",
            "Workflow Orchestration (Airflow / Dagster)",
            "Data Warehousing (Snowflake / BigQuery)",
            "Data Modeling (Star Schema / Data Vault)",
            "Lakehouse Architectures (Delta / Iceberg)",
            "Data Quality & Validation",
            "Infrastructure as Code for Data",
        ],
    ),
    10: DomainRegistryEntry(
        id=10,
        name="UI/UX Designer",
        slug="ui-ux-designer",
        category="design_product",
        status=DomainStatus.ACTIVE,
        description="User-centered product design, design systems, wireframing, interactive prototyping, and usability research.",
        is_enrollable=True,
        curriculum_ready=True,
        suggested_competencies=[
            "Design fundamentals",
            "Colour theory and typography",
            "User research and personas",
            "User journeys and information architecture",
            "Wireframing",
            "Prototyping",
            "Figma",
            "Design systems",
            "Responsive design",
            "Accessibility",
            "Usability testing",
            "Portfolio projects",
        ],
    ),
}


def get_domain_registry_entry(domain_id: int) -> DomainRegistryEntry | None:
    """Retrieves registry metadata for a domain by ID."""
    return DOMAIN_REGISTRY.get(domain_id)


def get_domain_registry_entry_by_name(name: str) -> DomainRegistryEntry | None:
    """Retrieves registry metadata for a domain by exact or normalized name."""
    clean = name.strip().lower()
    for entry in DOMAIN_REGISTRY.values():
        if entry.name.lower() == clean or entry.slug == clean:
            return entry
    return None


def list_all_registry_domains() -> list[DomainRegistryEntry]:
    """Returns the complete catalog of all 10 registered career domains."""
    return list(DOMAIN_REGISTRY.values())


def list_enrollable_registry_domains() -> list[DomainRegistryEntry]:
    """Returns only actively enrollable career domains (Domains 1-4)."""
    return [e for e in DOMAIN_REGISTRY.values() if e.is_enrollable]


def is_domain_enrollable(domain_id: int) -> tuple[bool, str | None]:
    """Checks whether a domain is eligible for student enrollment or track-switching.

    Returns:
        (is_enrollable, rejection_reason)
    """
    entry = get_domain_registry_entry(domain_id)
    if not entry:
        return True, None

    if entry.status == DomainStatus.AUTHORING_ONLY:
        active_names = ", ".join(e.name for e in list_enrollable_registry_domains())
        hint = f"Please select one of the active tracks: {active_names}." if active_names else "No domains are currently open for enrollment."
        return (
            False,
            f"The {entry.name} track is currently in authoring. Enrollment is temporarily paused while lessons and assessments are being authored. {hint}",
        )

    if entry.status == DomainStatus.COMING_SOON:
        return (
            False,
            f"The {entry.name} track is a proposed future domain (Coming Soon). Curriculum authoring is not yet active. Please select an active domain.",
        )

    return True, None


def is_domain_curriculum_ready(domain_id: int) -> tuple[bool, str | None]:
    """Checks whether a domain has an authored, usable curriculum ready for student learning.

    Returns:
        (is_ready, rejection_reason)
    """
    entry = get_domain_registry_entry(domain_id)
    if not entry or not entry.curriculum_ready:
        name = entry.name if entry else f"Domain {domain_id}"
        return (
            False,
            f"Learning content and assessments for {name} are not currently active. Please select an active career track.",
        )
    return True, None
