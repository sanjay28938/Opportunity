import random
from datetime import datetime, timezone
from typing import Any
from fastapi import HTTPException, status
from sqlalchemy import desc, select
from sqlalchemy.orm import Session

from app.models.checkpoint import CheckpointAttempt
from app.models.cohort import CohortCheckpoint
from app.models.milestone_exam import DomainMilestoneExam
from app.models.domain import Domain
from app.models.plan import Plan
from app.models.user import User
from app.schemas.checkpoint import (
    CheckpointExamResponse,
    CheckpointQuestion,
    CheckpointResultResponse,
    CheckpointStatusItem,
    CheckpointSummaryResponse,
    CheckpointLockStatusResponse,
)


# Curated question banks for domain phases to guarantee deterministic, high-quality milestone evaluations
PHASE_QUESTION_BANKS: dict[str, list[dict[str, Any]]] = {
    "web_fundamentals": [
        {
            "id": "web_q1",
            "concept": "Semantic HTML & Accessibility",
            "question": "Why should <main> and <article> semantic tags be preferred over generic <div> tags?",
            "options": [
                "They provide structural meaning to screen readers and search engines.",
                "They render styles automatically without requiring any CSS.",
                "They guarantee asynchronous server-side hydration in browsers.",
                "They restrict JavaScript execution to avoid XSS vulnerabilities.",
            ],
            "correct_index": 0,
            "explanation": "Semantic HTML tags improve accessibility for assistive technologies and enhance SEO metadata.",
        },
        {
            "id": "web_q2",
            "concept": "CSS Box Model & Flexbox",
            "question": "In the CSS box model, which property ensures padding and border are included within the element's total width and height?",
            "options": [
                "box-sizing: border-box;",
                "box-sizing: content-box;",
                "display: inline-block;",
                "overflow: hidden;",
            ],
            "correct_index": 0,
            "explanation": "'box-sizing: border-box' forces width and height to encompass content, padding, and border.",
        },
        {
            "id": "web_q3",
            "concept": "Modern JavaScript ES6+",
            "question": "What is the primary difference between 'let' and 'const' declarations in modern JavaScript?",
            "options": [
                "'const' prevents reassignment of the variable binding, while 'let' allows reassignment.",
                "'let' variables are globally hoisted, whereas 'const' variables are not.",
                "'const' makes objects completely immutable by freezing all nested properties.",
                "'let' can only be declared inside asynchronous functions.",
            ],
            "correct_index": 0,
            "explanation": "'const' creates an immutable variable binding (cannot be reassigned), though properties of objects bound to it can still be modified.",
        },
        {
            "id": "web_q4",
            "concept": "DOM Event Handling",
            "question": "What is the purpose of 'event.preventDefault()' in a form submission handler?",
            "options": [
                "It stops the browser from executing its default full-page reload on submit.",
                "It stops the event from bubbling up the parent DOM tree.",
                "It cancels pending asynchronous HTTP requests.",
                "It clears all input field values automatically.",
            ],
            "correct_index": 0,
            "explanation": "'event.preventDefault()' cancels default browser behavior such as full page reloads on form submissions.",
        },
        {
            "id": "web_q5",
            "concept": "Asynchronous JavaScript & Promises",
            "question": "When handling multiple independent API requests concurrently, which Promise method returns all results or fails fast on the first error?",
            "options": [
                "Promise.all()",
                "Promise.race()",
                "Promise.any()",
                "Promise.resolve()",
            ],
            "correct_index": 0,
            "explanation": "Promise.all() takes an iterable of promises and waits for all of them to resolve, rejecting immediately if any promise rejects.",
        },
        {
            "id": "web_q6",
            "concept": "RESTful API Design",
            "question": "Which HTTP method is considered idempotent and replaces an entire existing resource representation?",
            "options": [
                "PUT",
                "POST",
                "PATCH",
                "DELETE",
            ],
            "correct_index": 0,
            "explanation": "PUT is idempotent and conceptually replaces the entire target resource with the uploaded payload.",
        },
        {
            "id": "web_q7",
            "concept": "React Component Architecture",
            "question": "What is the main role of the 'key' prop when rendering a dynamic list in React?",
            "options": [
                "It helps React identify which items have changed, been added, or removed during reconciliation.",
                "It automatically indexes array items for CSS selectors.",
                "It encrypts DOM nodes to prevent client tampering.",
                "It binds local component state to browser localStorage.",
            ],
            "correct_index": 0,
            "explanation": "Keys provide identity hints to React's diffing algorithm to preserve element state across re-renders efficiently.",
        },
        {
            "id": "web_q8",
            "concept": "React State & Hooks",
            "question": "Why should state updates that depend on the previous state value use the callback form (e.g. setCount(prev => prev + 1))?",
            "options": [
                "To prevent race conditions caused by asynchronous batching of state updates.",
                "To force immediate synchronous re-rendering of the entire DOM tree.",
                "To bypass React's synthetic event wrapper.",
                "To allow garbage collection of previous state snapshots.",
            ],
            "correct_index": 0,
            "explanation": "React batches state updates; using functional updates ensures the calculation always receives the latest state value.",
        },
        {
            "id": "web_q9",
            "concept": "Relational Data Modeling & SQL",
            "question": "What is the primary function of a FOREIGN KEY constraint in a relational database?",
            "options": [
                "It enforces referential integrity between columns in two tables.",
                "It speeds up INSERT operations by disabling indexes.",
                "It converts text columns into JSON documents automatically.",
                "It replicates tables across multiple database nodes.",
            ],
            "correct_index": 0,
            "explanation": "Foreign keys enforce referential integrity by ensuring referenced rows exist in the parent table.",
        },
        {
            "id": "web_q10",
            "concept": "Production Security & Authentication",
            "question": "Where should a JWT access token be stored to minimize the risk of Cross-Site Scripting (XSS) extraction?",
            "options": [
                "In an HttpOnly, Secure, SameSite cookie or ephemeral in-memory state.",
                "In window.localStorage.",
                "In an unencrypted query string parameter.",
                "In an unescaped HTML data attribute.",
            ],
            "correct_index": 0,
            "explanation": "HttpOnly cookies cannot be accessed by client-side JavaScript, effectively safeguarding tokens against XSS theft.",
        },
    ],
    "java_enterprise": [
        {
            "id": "java_q1",
            "concept": "Java OOP & Memory Management",
            "question": "Where are object instances stored in Java memory, and how are unused instances deallocated?",
            "options": [
                "In the Heap; deallocated automatically by the Garbage Collector.",
                "In the Thread Stack; deallocated manually using the free() operator.",
                "In the Metaspace; deallocated when the method returns.",
                "In CPU registers; cleared after every bytecode instruction.",
            ],
            "correct_index": 0,
            "explanation": "All objects in Java reside on the Heap, and the JVM Garbage Collector reclaims memory from unreferenced objects.",
        },
        {
            "id": "java_q2",
            "concept": "Java Collections Framework",
            "question": "What is the average time complexity for get() and put() operations in a properly sized java.util.HashMap?",
            "options": [
                "O(1)",
                "O(log N)",
                "O(N)",
                "O(N log N)",
            ],
            "correct_index": 0,
            "explanation": "HashMap uses array hashing with bucket chaining (or red-black trees when collisons exceed treeify threshold) giving O(1) average time.",
        },
        {
            "id": "java_q3",
            "concept": "Spring Boot Dependency Injection",
            "question": "What is the primary benefit of Constructor Injection over Field Injection (@Autowired on fields) in Spring Boot?",
            "options": [
                "It makes classes easier to unit test with mocks and enforces immutability with 'final' fields.",
                "It runs faster by skipping Java bytecode verification.",
                "It prevents circular dependency graphs from ever being designed.",
                "It automatically converts beans into distributed microservices.",
            ],
            "correct_index": 0,
            "explanation": "Constructor injection allows dependencies to be declared final, ensures instances are fully initialized, and simplifies pure unit testing.",
        },
        {
            "id": "java_q4",
            "concept": "Hibernate / JPA Relational Persistence",
            "question": "How do you prevent the notorious 'N+1 Selects' query problem when loading related entities in Spring Data JPA?",
            "options": [
                "Use JOIN FETCH in JPQL or EntityGraphs instead of default lazy loading iterations.",
                "Set fetch type to EAGER on every @OneToMany relationship.",
                "Disable transactions on all service methods.",
                "Store foreign keys as raw strings without relational mappings.",
            ],
            "correct_index": 0,
            "explanation": "JOIN FETCH or @EntityGraph fetches parent and associated entities in a single SQL query, avoiding N subsequent queries.",
        },
        {
            "id": "java_q5",
            "concept": "Concurrency & Virtual Threads (Project Loom)",
            "question": "What is the architectural purpose of Java 21+ Virtual Threads compared to traditional platform threads?",
            "options": [
                "They are lightweight user-mode threads managed by the JVM, allowing millions of concurrent I/O-bound tasks.",
                "They execute code concurrently on the GPU rather than the CPU.",
                "They eliminate the need for synchronization primitives like locks.",
                "They compile Java bytecode directly into C++ assembly.",
            ],
            "correct_index": 0,
            "explanation": "Virtual threads decoupling task execution from OS threads, allowing high-throughput request-per-thread models without high memory overhead.",
        },
        {
            "id": "java_q6",
            "concept": "Spring Boot REST Validation",
            "question": "Which annotation triggers standard Bean Validation (e.g. @NotNull, @Size) on a controller request body in Spring Boot?",
            "options": [
                "@Valid or @Validated",
                "@ResponseBody",
                "@Transactional",
                "@CrossOrigin",
            ],
            "correct_index": 0,
            "explanation": "@Valid / @Validated instructs the Spring framework to validate the incoming DTO against its constraint annotations.",
        },
        {
            "id": "java_q7",
            "concept": "Distributed Architecture & Caching",
            "question": "In a distributed Spring Boot deployment, why is Redis preferred over in-memory Caffeine cache for user sessions?",
            "options": [
                "Redis provides a shared, centralized cache accessible across multiple load-balanced application instances.",
                "Redis runs directly inside the JVM heap without serialization.",
                "Redis eliminates network round-trip latency.",
                "Redis replaces all relational databases permanently.",
            ],
            "correct_index": 0,
            "explanation": "In multi-instance production environments, an external distributed cache ensures all servers share the same session state.",
        },
        {
            "id": "java_q8",
            "concept": "Microservices Communication",
            "question": "When decoupling microservices asynchronously to handle high-volume spikes, which architectural component is standard?",
            "options": [
                "An event streaming message broker like Apache Kafka or RabbitMQ.",
                "Synchronous REST calls with long timeouts.",
                "Direct database sharing between microservices.",
                "Polling a shared CSV file over SFTP.",
            ],
            "correct_index": 0,
            "explanation": "Message brokers provide asynchronous buffering, loose coupling, and guaranteed at-least-once delivery between microservices.",
        },
        {
            "id": "java_q9",
            "concept": "Automated Testing with JUnit 5 & Mockito",
            "question": "In JUnit 5 and Mockito, what is the role of 'verify(mockService, times(1)).doWork()'?",
            "options": [
                "It asserts that the mock object method was invoked exactly once with expected parameters.",
                "It records the execution time of the mocked method.",
                "It disables exception throwing inside the mocked method.",
                "It compiles the test class into a bytecode jar.",
            ],
            "correct_index": 0,
            "explanation": "verify() asserts interactions with mock objects, proving that the unit under test invoked expected collaborator methods.",
        },
        {
            "id": "java_q10",
            "concept": "Containerization & Production Deployment",
            "question": "What is the primary benefit of multi-stage Docker builds when containerizing Spring Boot applications?",
            "options": [
                "It keeps the final production Docker image small by leaving Maven/Gradle build tools in the intermediate stage.",
                "It runs Spring Boot in debug mode without JVM flags.",
                "It prevents containers from crashing on OutOfMemory errors.",
                "It automatically connects to production databases without credentials.",
            ],
            "correct_index": 0,
            "explanation": "Multi-stage builds decouple the heavy build environment (JDK, build tools) from the minimal runtime image (JRE only), reducing image size and attack surface.",
        },
    ],
    "python_systems": [
        {
            "id": "py_q1",
            "concept": "Python Syntax & Memory Model",
            "question": "How does Python handle memory management and object cleanup?",
            "options": [
                "Through reference counting complemented by a cyclic garbage collector.",
                "By requiring explicit delete operators on all variables.",
                "Through manual pointer allocation and deallocation in the C runtime.",
                "By persisting all objects onto disk in SQLite.",
            ],
            "correct_index": 0,
            "explanation": "CPython uses reference counting as its primary mechanism and a generational garbage collector to identify and clear reference cycles.",
        },
        {
            "id": "py_q2",
            "concept": "FastAPI & Pydantic v2",
            "question": "What is the primary function of Pydantic models when used as request parameters in FastAPI routes?",
            "options": [
                "Automatic request body parsing, strict type validation, and OpenAPI schema generation.",
                "Database connection pooling and SQL query generation.",
                "Handling JWT cryptographic signature decryption.",
                "Compressing HTTP response payloads with gzip.",
            ],
            "correct_index": 0,
            "explanation": "Pydantic performs runtime validation and type coercion against defined schema annotations and powers interactive Swagger documentation.",
        },
        {
            "id": "py_q3",
            "concept": "AsyncIO & Non-Blocking I/O",
            "question": "In Python AsyncIO, what occurs when an 'await' expression is reached inside an async coroutine?",
            "options": [
                "Execution yields control back to the event loop so other concurrent tasks can run while waiting for I/O.",
                "The entire Python operating system thread blocks until the network response completes.",
                "A new OS process is spawned to execute the awaited operation in isolation.",
                "Python restarts the interpreter to free memory buffers.",
            ],
            "correct_index": 0,
            "explanation": "'await' suspends the coroutine and returns control to the single-threaded event loop, enabling high concurrency across network and disk I/O.",
        },
        {
            "id": "py_q4",
            "concept": "SQLAlchemy ORM & Migrations",
            "question": "Why should database schema changes always be managed through Alembic migrations rather than Base.metadata.create_all()?",
            "options": [
                "Alembic tracks versioned, reversible schema migrations without dropping or corrupting existing production data.",
                "create_all() does not work with PostgreSQL or MySQL databases.",
                "Alembic automatically optimizes relational queries with AI indexes.",
                "create_all() is deprecated in Python 3.12.",
            ],
            "correct_index": 0,
            "explanation": "create_all() cannot alter existing columns or apply backward-compatible evolutions; Alembic provides a deterministic version-controlled migration trail.",
        },
        {
            "id": "py_q5",
            "concept": "Asynchronous Background Tasks",
            "question": "When an API needs to generate a large PDF report taking 30 seconds, how should it be structured to prevent blocking the HTTP client?",
            "options": [
                "Offload the heavy generation task to an asynchronous worker queue (e.g. Celery / Redis) and return 202 Accepted.",
                "Increase the client HTTP timeout to 60 seconds.",
                "Run the computation synchronously in the route handler with a while loop.",
                "Store the report payload in the client URL query parameter.",
            ],
            "correct_index": 0,
            "explanation": "Long-running tasks must be offloaded to background workers to keep HTTP request-response cycles fast (<100ms) and protect server capacity.",
        },
        {
            "id": "py_q6",
            "concept": "Python Data Structures",
            "question": "What is the average lookup time complexity in a Python dictionary (dict)?",
            "options": [
                "O(1)",
                "O(log N)",
                "O(N)",
                "O(N^2)",
            ],
            "correct_index": 0,
            "explanation": "Python dictionaries use hash tables under the hood, delivering O(1) average lookup, insertion, and deletion.",
        },
        {
            "id": "py_q7",
            "concept": "Pytest Automation & Fixtures",
            "question": "In pytest, what is the role of a fixture with 'autouse=True'?",
            "options": [
                "It automatically runs before each test in its scope without needing to be explicitly passed as a test argument.",
                "It skips failed test assertions silently.",
                "It converts async coroutines into synchronous functions.",
                "It automatically seeds the production database with mock records.",
            ],
            "correct_index": 0,
            "explanation": "autouse fixtures execute automatically for every test in their declared scope (function, module, or session), useful for database rollbacks.",
        },
        {
            "id": "py_q8",
            "concept": "API Rate Limiting & Protection",
            "question": "Which algorithm is commonly used to protect REST API endpoints against burst traffic while smoothing out rate limits?",
            "options": [
                "Token Bucket or Leaky Bucket algorithm.",
                "Bubble Sort algorithm.",
                "Dijkstra's shortest path algorithm.",
                "K-Means clustering algorithm.",
            ],
            "correct_index": 0,
            "explanation": "Token/Leaky Bucket algorithms enforce sliding window rate limits, permitting controlled bursts while capping sustained throughput.",
        },
        {
            "id": "py_q9",
            "concept": "Security & Sensitive Data Hygiene",
            "question": "How should secret environment variables (e.g. GEMINI_API_KEY, SECRET_KEY) be managed in production Python services?",
            "options": [
                "Loaded at runtime via environment variables using pydantic-settings, never hardcoded in git.",
                "Hardcoded in backend/app/config.py for faster startup.",
                "Pushed to public GitHub repositories so CI/CD can read them.",
                "Stored in frontend client JavaScript bundles.",
            ],
            "correct_index": 0,
            "explanation": "Secrets must always be injected at runtime via environment variables or secret managers to prevent leakage in version control.",
        },
        {
            "id": "py_q10",
            "concept": "Docker & Production Deployment",
            "question": "What is the recommended production WSGI/ASGI server setup for running FastAPI services in Linux containers?",
            "options": [
                "Uvicorn workers managed by Gunicorn or single Uvicorn process behind an ingress reverse proxy.",
                "Python's built-in http.server module.",
                "Running 'uvicorn --reload' directly in production.",
                "Flask development server.",
            ],
            "correct_index": 0,
            "explanation": "Gunicorn with UvicornWorker processes (or containerized Uvicorn behind Nginx/Traefik) provides process management and high throughput.",
        },
    ],
    "data_analytics": [
        {
            "id": "data_q1",
            "concept": "SQL Window Functions",
            "question": "What is the difference between ROW_NUMBER(), RANK(), and DENSE_RANK() in SQL?",
            "options": [
                "RANK() skips numbers on ties; DENSE_RANK() does not skip numbers; ROW_NUMBER() assigns strictly unique sequential integers.",
                "ROW_NUMBER() only works on string columns; RANK() only works on numeric columns.",
                "DENSE_RANK() ignores PARTITION BY clauses.",
                "They are exact synonyms in ANSI SQL.",
            ],
            "correct_index": 0,
            "explanation": "Ties produce identical ranks: RANK leaves gaps (1, 2, 2, 4), DENSE_RANK does not (1, 2, 2, 3), while ROW_NUMBER always increments monotonically.",
        },
        {
            "id": "data_q2",
            "concept": "Pandas Vectorized Operations",
            "question": "Why are vectorized Pandas operations (e.g. df['c'] = df['a'] + df['b']) substantially faster than iterating rows with a for-loop?",
            "options": [
                "They execute contiguous memory operations implemented in compiled C/C++ without Python interpreter loop overhead.",
                "They compress data into zip files during execution.",
                "They skip datatype validation entirely.",
                "They run asynchronously on separate CPU threads automatically.",
            ],
            "correct_index": 0,
            "explanation": "NumPy and Pandas vectorization pushes repetitive array loops into low-level C SIMD execution with zero Python per-iteration boxing.",
        },
        {
            "id": "data_q3",
            "concept": "Dimensional Data Modeling",
            "question": "In a Star Schema data warehouse model, what distinguishes Fact tables from Dimension tables?",
            "options": [
                "Fact tables store numerical business metrics and events; Dimension tables store descriptive context (who, what, where).",
                "Fact tables only store text strings; Dimension tables only store integers.",
                "Dimension tables are updated every second; Fact tables are updated once a year.",
                "Fact tables are always normalized to 3NF; Dimension tables are never indexed.",
            ],
            "correct_index": 0,
            "explanation": "Facts capture quantifiable business events (e.g. revenue, clicks, quantities) keyed to surrounding dimensional contexts (customers, products, dates).",
        },
        {
            "id": "data_q4",
            "concept": "Data Cleaning & Null Hygiene",
            "question": "When analyzing customer churn, what is the danger of blindly filling missing numeric values with the column mean (df.fillna(mean))?",
            "options": [
                "It distorts the variance of the distribution and can bias machine learning models if data is not missing completely at random (MCAR).",
                "It crashes the Pandas runtime with memory fragmentation.",
                "It converts integers into complex numbers.",
                "It deletes all rows containing null values automatically.",
            ],
            "correct_index": 0,
            "explanation": "Mean imputation reduces natural variance, ignores underlying subgroups, and can inject severe bias if the missingness pattern conveys signal.",
        },
        {
            "id": "data_q5",
            "concept": "A/B Testing & Hypothesis Testing",
            "question": "In an A/B experimentation test, what does a p-value of 0.03 indicate when testing with an alpha threshold of 0.05?",
            "options": [
                "The observed difference is statistically significant (reject the null hypothesis under the 5% threshold).",
                "There is a 97% probability that the alternative hypothesis is false.",
                "The experiment must be run for 3 more weeks to gather data.",
                "The sample size was too small to draw any conclusions.",
            ],
            "correct_index": 0,
            "explanation": "A p-value < alpha (0.03 < 0.05) indicates that if the null hypothesis were true, an effect this extreme would occur <3% of the time, warranting rejection.",
        },
        {
            "id": "data_q6",
            "concept": "Modern Analytical Engines (DuckDB)",
            "question": "What architectural feature makes columnar databases like DuckDB and ClickHouse exceptionally fast for analytical queries (OLAP)?",
            "options": [
                "Data is stored column-by-column on disk, so queries only read the specific columns requested without loading entire row records.",
                "They disable relational joins completely to save CPU cycles.",
                "They convert all queries into static web pages.",
                "They only execute in browser WebAssembly.",
            ],
            "correct_index": 0,
            "explanation": "Columnar storage minimizes I/O by fetching only relevant columns, allowing high compression and vectorized CPU processing.",
        },
        {
            "id": "data_q7",
            "concept": "Data Visualization & Communication",
            "question": "Which visualization type is best suited for displaying the distribution and potential outliers of a continuous numerical variable?",
            "options": [
                "Box Plot or Histogram.",
                "Pie Chart.",
                "Treemap.",
                "Network Graph.",
            ],
            "correct_index": 0,
            "explanation": "Box plots and histograms clearly show medians, quartiles, skewness, and individual outlier data points beyond 1.5 * IQR.",
        },
        {
            "id": "data_q8",
            "concept": "Applied Machine Learning Evaluation",
            "question": "Why is Accuracy often a misleading metric for evaluating models on highly imbalanced datasets (e.g. 99% non-fraud, 1% fraud)?",
            "options": [
                "A naive model that predicts 'non-fraud' for every single sample achieves 99% accuracy while detecting zero fraud cases.",
                "Accuracy can only be computed for regression problems.",
                "Accuracy calculations overflow on float64 datatypes.",
                "Imbalanced datasets cannot be evaluated mathematically.",
            ],
            "correct_index": 0,
            "explanation": "In skewed classes, high accuracy masks a completely useless model; Precision, Recall, and F1-Score (or PR-AUC) must be used instead.",
        },
        {
            "id": "data_q9",
            "concept": "ETL Pipelines & Data Orchestration",
            "question": "In modern data engineering, what is the primary distinction between ETL (Extract-Transform-Load) and ELT (Extract-Load-Transform)?",
            "options": [
                "In ELT, raw data is loaded directly into the cloud warehouse first, and transformations are executed using the warehouse's compute engine.",
                "ETL requires cloud storage, while ELT only runs on on-premise servers.",
                "ELT does not support SQL transformations.",
                "ETL is an obsolete acronym that has no difference from ELT.",
            ],
            "correct_index": 0,
            "explanation": "ELT leverages modern high-capacity cloud data warehouses (Snowflake, BigQuery) to transform scalable raw data in-place after loading.",
        },
        {
            "id": "data_q10",
            "concept": "Interactive Dashboarding (Streamlit)",
            "question": "In Streamlit application development, what is the purpose of the '@st.cache_data' decorator?",
            "options": [
                "It caches the return value of expensive data loading functions so they don't re-run on every user widget interaction.",
                "It encrypts the dashboard URL on public networks.",
                "It converts Python scripts into native mobile apps.",
                "It schedules cron jobs to scrape external websites.",
            ],
            "correct_index": 0,
            "explanation": "Streamlit reruns the whole script upon widget state changes; @st.cache_data avoids repeating heavy SQL queries or CSV parsing.",
        },
    ],
}


def _detect_bank_key(domain_role: str, phase_name: str) -> str:
    """Selects the most appropriate question bank based on role and phase."""
    role_lower = (domain_role or "").lower()
    if "java" in role_lower:
        return "java_enterprise"
    elif "data" in role_lower or "analyst" in role_lower or "analytics" in role_lower:
        return "data_analytics"
    elif "python" in role_lower:
        return "python_systems"
    return "web_fundamentals"


def get_checkpoint_lock_status(
    db: Session,
    plan_id: int,
    checkpoint_index: int,
    user_id: int,
) -> CheckpointLockStatusResponse:
    """Returns safe metadata regarding whether a checkpoint exam is approved, scheduled, or locked."""
    stmt = select(Plan).where(Plan.id == plan_id, Plan.user_id == user_id)
    plan = db.scalar(stmt)
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found or unauthorized access.")

    user = db.scalar(select(User).where(User.id == user_id))

    schedule = plan.checkpoint_schedule or []
    target_item = next(
        (c for c in schedule if c.get("checkpoint_index") == checkpoint_index),
        None,
    )
    phase_name = target_item.get("phase_name", f"Phase {checkpoint_index}") if target_item else f"Phase {checkpoint_index}"

    # Check for Head Admin custom milestone exam
    domain = db.scalar(select(Domain).where(Domain.name == plan.target_role))
    domain_id = domain.id if domain else None
    custom_exam = None
    if domain_id:
        custom_exam = db.scalar(
            select(DomainMilestoneExam).where(
                DomainMilestoneExam.domain_id == domain_id,
                DomainMilestoneExam.checkpoint_index == checkpoint_index,
                DomainMilestoneExam.is_active.is_(True),
            )
        )

    time_limit = custom_exam.time_limit_minutes if custom_exam else 30
    total_q = len(custom_exam.questions) if (custom_exam and custom_exam.questions) else 10

    # Determine college cohort checkpoint gate
    if user and user.college_id:
        cp = db.scalar(
            select(CohortCheckpoint).where(
                CohortCheckpoint.college_id == user.college_id,
                CohortCheckpoint.checkpoint_index == checkpoint_index,
            )
        )
        if cp:
            now = datetime.now(timezone.utc)
            approval_status = cp.approval_status or "not_requested"
            is_approved = (approval_status == "approved")
            is_scheduled = (cp.status in ("scheduled", "open"))
            mode = cp.mode or "open_window"

            if cp.status == "open":
                return CheckpointLockStatusResponse(
                    checkpoint_index=checkpoint_index,
                    phase_name=phase_name,
                    approval_status=approval_status,
                    is_approved=True,
                    is_scheduled=True,
                    scheduled_date=cp.scheduled_date,
                    can_start=True,
                    mode=mode,
                    time_limit_minutes=time_limit,
                    total_questions=total_q,
                    reason_locked=None,
                )

            if not is_approved:
                return CheckpointLockStatusResponse(
                    checkpoint_index=checkpoint_index,
                    phase_name=phase_name,
                    approval_status=approval_status,
                    is_approved=False,
                    is_scheduled=is_scheduled,
                    scheduled_date=cp.scheduled_date,
                    can_start=False,
                    mode=mode,
                    time_limit_minutes=time_limit,
                    total_questions=total_q,
                    reason_locked=f"Milestone Exam #{checkpoint_index} has not been approved by Head Administration yet.",
                )

            sched_dt = cp.scheduled_date
            if sched_dt and sched_dt.tzinfo is None:
                sched_dt = sched_dt.replace(tzinfo=timezone.utc)

                if sched_dt and sched_dt > now:
                    sched_str = sched_dt.strftime("%Y-%m-%d %H:%M UTC")
                    return CheckpointLockStatusResponse(
                        checkpoint_index=checkpoint_index,
                        phase_name=phase_name,
                        approval_status=approval_status,
                        is_approved=True,
                        is_scheduled=True,
                        scheduled_date=sched_dt,
                        can_start=False,
                        mode=mode,
                        time_limit_minutes=time_limit,
                        total_questions=total_q,
                        reason_locked=f"Milestone Exam #{checkpoint_index} is scheduled for {sched_str}. Questions remain confidential and locked until the exam begins.",
                    )

            return CheckpointLockStatusResponse(
                checkpoint_index=checkpoint_index,
                phase_name=phase_name,
                approval_status=approval_status,
                is_approved=True,
                is_scheduled=True,
                scheduled_date=cp.scheduled_date,
                can_start=True,
                mode=mode,
                time_limit_minutes=time_limit,
                total_questions=total_q,
                reason_locked=None,
            )

    # Independent student
    return CheckpointLockStatusResponse(
        checkpoint_index=checkpoint_index,
        phase_name=phase_name,
        approval_status="approved",
        is_approved=True,
        is_scheduled=True,
        scheduled_date=None,
        can_start=True,
        mode="open_window",
        time_limit_minutes=time_limit,
        total_questions=total_q,
        reason_locked=None,
    )


def get_checkpoint_exam(
    db: Session,
    plan_id: int,
    checkpoint_index: int,
    user_id: int,
) -> CheckpointExamResponse:
    """Generates concept-calibrated MCQs for a plan's 20-day milestone, strictly gating unapproved/future exams."""
    stmt = select(Plan).where(Plan.id == plan_id, Plan.user_id == user_id)
    plan = db.scalar(stmt)
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found or unauthorized access.")

    user = db.scalar(select(User).where(User.id == user_id))

    # GATING: If user belongs to a college, enforce approval and schedule datetime lock
    if user and user.college_id:
        cp = db.scalar(
            select(CohortCheckpoint).where(
                CohortCheckpoint.college_id == user.college_id,
                CohortCheckpoint.checkpoint_index == checkpoint_index,
            )
        )
        if cp:
            if cp.status != "open" and cp.approval_status != "approved":
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Milestone Exam #{checkpoint_index} has not been approved by Head Administration yet.",
                )
            now = datetime.now(timezone.utc)
            sched_dt = cp.scheduled_date
            if sched_dt and sched_dt.tzinfo is None:
                sched_dt = sched_dt.replace(tzinfo=timezone.utc)

            if cp.status != "open" and (sched_dt and sched_dt > now):
                sched_str = sched_dt.strftime("%Y-%m-%d %H:%M UTC")
                raise HTTPException(
                    status_code=status.HTTP_403_FORBIDDEN,
                    detail=f"Milestone Exam #{checkpoint_index} is scheduled for {sched_str}. Questions are confidential and locked until the exam begins.",
                )

    # Find checkpoint item in schedule
    schedule = plan.checkpoint_schedule or []
    target_item = next(
        (c for c in schedule if c.get("checkpoint_index") == checkpoint_index),
        None,
    )

    if not target_item:
        phase_name = f"Phase {checkpoint_index}: Milestone Evaluation"
        day_number = checkpoint_index * 20
        target_concepts = ["Core Architecture", "Problem Solving", "System Design"]
    else:
        phase_name = target_item.get("phase_name", f"Phase {checkpoint_index}")
        day_number = target_item.get("day_number", checkpoint_index * 20)
        target_concepts = target_item.get("target_concepts", ["Core Domain Concepts"])

    # Check for Head Admin custom milestone exam in DB first
    domain = db.scalar(select(Domain).where(Domain.name == plan.target_role))
    domain_id = domain.id if domain else None
    custom_exam = None
    if domain_id:
        custom_exam = db.scalar(
            select(DomainMilestoneExam).where(
                DomainMilestoneExam.domain_id == domain_id,
                DomainMilestoneExam.checkpoint_index == checkpoint_index,
                DomainMilestoneExam.is_active.is_(True),
            )
        )

    if custom_exam and custom_exam.questions:
        time_limit = custom_exam.time_limit_minutes
        questions_raw = list(custom_exam.questions)
        # Deterministic shuffle by user & checkpoint
        rng = random.Random(f"{plan_id}_{checkpoint_index}_{day_number}")
        rng.shuffle(questions_raw)

        questions_for_student: list[CheckpointQuestion] = []
        for q in questions_raw:
            opts = list(q.get("options", []))
            questions_for_student.append(
                CheckpointQuestion(
                    id=str(q.get("id", "")),
                    question_text=q.get("question_text") or q.get("question", ""),
                    options=opts,
                    concept=q.get("concept", "Technical Concept"),
                )
            )

        return CheckpointExamResponse(
            checkpoint_index=checkpoint_index,
            phase_name=custom_exam.title or phase_name,
            day_number=day_number,
            target_concepts=target_concepts,
            total_questions=len(questions_for_student),
            time_limit_minutes=time_limit,
            questions=questions_for_student,
        )

    # Fallback to curated default question bank
    bank_key = _detect_bank_key(plan.target_role, phase_name)
    bank_questions = PHASE_QUESTION_BANKS.get(bank_key, PHASE_QUESTION_BANKS["web_fundamentals"])

    rng = random.Random(f"{plan_id}_{checkpoint_index}_{day_number}")
    shuffled_bank = list(bank_questions)
    rng.shuffle(shuffled_bank)
    selected_raw = shuffled_bank[:10]

    questions_for_student: list[CheckpointQuestion] = []
    for q in selected_raw:
        opts = list(q["options"])
        questions_for_student.append(
            CheckpointQuestion(
                id=str(q["id"]),
                question_text=q["question"],
                options=opts,
                concept=q["concept"],
            )
        )

    return CheckpointExamResponse(
        checkpoint_index=checkpoint_index,
        phase_name=phase_name,
        day_number=day_number,
        target_concepts=target_concepts,
        total_questions=len(questions_for_student),
        time_limit_minutes=30,
        questions=questions_for_student,
    )


def submit_checkpoint_exam(
    db: Session,
    plan_id: int,
    checkpoint_index: int,
    user_id: int,
    answers: dict[str, str],
) -> CheckpointResultResponse:
    """Evaluates student's milestone exam against Head Admin custom questions or default bank."""
    stmt = select(Plan).where(Plan.id == plan_id, Plan.user_id == user_id)
    plan = db.scalar(stmt)
    if not plan:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Plan not found or unauthorized access.")

    schedule = plan.checkpoint_schedule or []
    target_item = next(
        (c for c in schedule if c.get("checkpoint_index") == checkpoint_index),
        None,
    )
    phase_name = target_item.get("phase_name", f"Phase {checkpoint_index}") if target_item else f"Phase {checkpoint_index}"

    # Check for Head Admin custom milestone exam in DB first
    domain = db.scalar(select(Domain).where(Domain.name == plan.target_role))
    domain_id = domain.id if domain else None
    custom_exam = None
    if domain_id:
        custom_exam = db.scalar(
            select(DomainMilestoneExam).where(
                DomainMilestoneExam.domain_id == domain_id,
                DomainMilestoneExam.checkpoint_index == checkpoint_index,
                DomainMilestoneExam.is_active.is_(True),
            )
        )

    if custom_exam and custom_exam.questions:
        all_questions = {str(q.get("id")): q for q in custom_exam.questions}
        pass_threshold = custom_exam.passing_percentage
        phase_title = custom_exam.title or phase_name
    else:
        bank_key = _detect_bank_key(plan.target_role, phase_name)
        all_questions = {str(q["id"]): q for q in PHASE_QUESTION_BANKS.get(bank_key, PHASE_QUESTION_BANKS["web_fundamentals"])}
        pass_threshold = 60.0
        phase_title = phase_name

    score = 0
    total = max(1, len(answers))
    weak_concepts: list[str] = []
    audit_answers: dict[str, Any] = {}

    for q_id, selected_opt in answers.items():
        q_meta = all_questions.get(str(q_id))
        if not q_meta:
            continue
        correct_idx = q_meta["correct_index"]
        correct_answer = q_meta["options"][correct_idx]
        is_correct = selected_opt.strip().lower() == correct_answer.strip().lower()
        if is_correct:
            score += 1
        else:
            concept = q_meta.get("concept", "General Concept")
            if concept not in weak_concepts:
                weak_concepts.append(concept)

        audit_answers[str(q_id)] = {
            "selected": selected_opt,
            "correct": correct_answer,
            "is_correct": is_correct,
            "concept": q_meta.get("concept"),
        }

    percentage = round((score / len(answers)) * 100, 1) if answers else 0.0
    passed = percentage >= pass_threshold

    clean_phase = phase_title.split(":")[1].strip() if ":" in phase_title else phase_title
    badge_unlocked = f"🏆 Phase {checkpoint_index} Certified: {clean_phase}" if passed else None

    remediation_advice: list[str] = []
    if not passed:
        for c in weak_concepts[:3]:
            remediation_advice.append(f"Review core fundamentals of '{c}' and re-practice associated exercises.")
        remediation_advice.append("Review day tasks and retake this 20-day milestone exam when confident.")

    # Persist attempt
    attempt = CheckpointAttempt(
        user_id=user_id,
        plan_id=plan_id,
        checkpoint_index=checkpoint_index,
        phase_name=phase_title,
        total_questions=len(answers),
        score=score,
        percentage=percentage,
        passed=passed,
        answers_json=audit_answers,
        weak_concepts=weak_concepts,
        completed_at=datetime.now(timezone.utc),
    )
    db.add(attempt)
    db.commit()
    db.refresh(attempt)

    return CheckpointResultResponse(
        checkpoint_index=checkpoint_index,
        phase_name=phase_title,
        score=score,
        total_questions=len(answers),
        percentage=percentage,
        passed=passed,
        weak_concepts=weak_concepts,
        badge_unlocked=badge_unlocked,
        remediation_advice=remediation_advice,
        completed_at=attempt.completed_at,
    )


def get_checkpoint_summary(
    db: Session,
    plan_id: int,
    user_id: int,
) -> CheckpointSummaryResponse:
    """Calculates completion status, scores, and unlocked badges across all scheduled checkpoints."""
    stmt = select(Plan).where(Plan.id == plan_id, Plan.user_id == user_id)
    plan = db.scalar(stmt)
    if not plan:
        raise ValueError("Plan not found or unauthorized access.")

    # Fetch all attempts for this plan
    att_stmt = (
        select(CheckpointAttempt)
        .where(CheckpointAttempt.plan_id == plan_id, CheckpointAttempt.user_id == user_id)
        .order_by(desc(CheckpointAttempt.completed_at))
    )
    attempts = db.scalars(att_stmt).all()

    # Index attempts by checkpoint_index
    passed_checkpoints: set[int] = set()
    latest_attempts: dict[int, CheckpointAttempt] = {}
    for a in attempts:
        if a.passed:
            passed_checkpoints.add(a.checkpoint_index)
        if a.checkpoint_index not in latest_attempts:
            latest_attempts[a.checkpoint_index] = a

    schedule = plan.checkpoint_schedule or []
    items: list[CheckpointStatusItem] = []

    for idx, c in enumerate(schedule, start=1):
        c_idx = c.get("checkpoint_index", idx)
        phase_name = c.get("phase_name", f"Phase {c_idx}")
        day_number = c.get("day_number", c_idx * 20)
        scheduled_date = c.get("scheduled_date", "")
        target_concepts = c.get("target_concepts", [])

        is_passed = c_idx in passed_checkpoints
        latest = latest_attempts.get(c_idx)

        clean_phase = phase_name.split(":")[1].strip() if ":" in phase_name else phase_name
        badge = f"🏆 Phase {c_idx} Certified: {clean_phase}" if is_passed else None

        if is_passed:
            status = "passed"
        elif latest and not latest.passed:
            status = "failed"
        elif c_idx == 1 or (c_idx - 1) in passed_checkpoints:
            status = "ready"
        else:
            status = "locked"

        items.append(
            CheckpointStatusItem(
                checkpoint_index=c_idx,
                phase_name=phase_name,
                day_number=day_number,
                scheduled_date=scheduled_date,
                target_concepts=target_concepts,
                status=status,
                last_score=latest.percentage if latest else None,
                passed_at=latest.completed_at if is_passed and latest else None,
                badge=badge,
            )
        )

    total_passed = len(passed_checkpoints)
    total_count = len(schedule)
    overall_badge = None
    if total_passed >= total_count and total_count > 0:
        overall_badge = f"🌟 Master Graduate: {plan.target_role}"
    elif total_passed >= max(1, total_count // 2):
        overall_badge = f"⚡ Mid-Program Achiever: {plan.target_role}"

    return CheckpointSummaryResponse(
        plan_id=plan_id,
        total_checkpoints=total_count,
        total_passed=total_passed,
        overall_milestone_badge=overall_badge,
        checkpoints=items,
    )
