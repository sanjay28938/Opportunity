"""Curated Template Plan Generator for OpportunityAI.

Fallback generator triggered when the AI provider is unavailable (503/504/429).
Personalized strictly through deterministic code logic:
- Removes topics the student already knows
- Scales step hours and phase duration to hours_per_week
- Calibrates starting phase by year of study and existing skill depth
"""
from typing import Any
from app.schemas.plan import (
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


def generate_template_plan(profile: Any) -> PlanResult:
    """Generates a curated template plan tailored deterministically by code."""
    if isinstance(profile, dict):
        p_data = profile
    elif hasattr(profile, "model_dump"):
        p_data = profile.model_dump()
    elif hasattr(profile, "__dict__"):
        p_data = {k: v for k, v in profile.__dict__.items() if not k.startswith("_")}
    else:
        p_data = {}

    target_role = p_data.get("target_role", "Web Developer")
    raw_skills = p_data.get("skills", [])
    skills = [s.strip() for s in raw_skills if s and s.strip()]
    skills_lower = {s.lower() for s in skills}
    hours_per_week = max(1, min(60, int(p_data.get("hours_per_week", 15))))
    year = int(p_data.get("year_of_study", 2))
    course = p_data.get("course", "Engineering")
    college = p_data.get("college_name", "College")
    is_web = target_role == "Web Developer"

    # Pacing: calculate hours per step based on weekly commitment
    # e.g. for 15 hrs/week with 2 steps per week -> ~7-8 hrs per step
    step_hours = max(2, min(15, hours_per_week // 2))

    # --- 1. Roles Analysis ---
    if is_web:
        web_fit: FitLevel = "high" if len(skills) >= 2 else "medium"
        data_fit: FitLevel = "medium" if any("python" in s for s in skills_lower) else "low"

        web_strengths = skills if skills else ["Programming fundamentals", "Logical decomposition"]
        web_reasons = [
            f"Curated standard pathway aligned with your stated target role of {target_role}.",
            f"Coursework in {course} (Year {year}) provides sufficient foundation for web architecture.",
            f"Existing skills ({', '.join(skills) if skills else 'general engineering'}) provide launchpad for application development.",
        ]
        data_strengths = ["Structured reasoning", "Algorithmic thinking"]
        data_reasons = [
            "Alternative analytical track requiring additional statistical and modeling foundations.",
            "Can serve as an optional secondary pathway after core web API mastery.",
        ]
    else:
        data_fit = "high" if any(k in skills_lower for k in ("python", "sql", "math")) else "medium"
        web_fit = "medium" if any(k in skills_lower for k in ("javascript", "html", "react")) else "low"

        data_strengths = skills if skills else ["Analytical mindset", "Mathematical logic"]
        data_reasons = [
            f"Curated standard pathway aligned with your stated target role of {target_role}.",
            f"Academic background in {course} provides a strong base for data manipulation and pipelines.",
            f"Prior exposure to {', '.join(skills) if skills else 'logic'} accelerates data workflow learning.",
        ]
        web_strengths = ["System logic", "Data formatting"]
        web_reasons = [
            "Complementary pathway for building interactive dashboards and API gateways.",
            "Requires learning modern UI component architectures and client-side protocols.",
        ]

    roles_analysis = RolesAnalysis(
        roles=[
            RoleFit(
                role_name="Web Developer",
                fit_level=web_fit,
                reasons=web_reasons,
                strengths=web_strengths,
            ),
            RoleFit(
                role_name="Data/AI Beginner",
                fit_level=data_fit,
                reasons=data_reasons,
                strengths=data_strengths,
            ),
        ]
    )

    # --- 2. Skill Gaps (Filtered by what student already knows) ---
    existing_strengths: list[SkillItem] = [
        SkillItem(
            skill=s,
            priority="medium",
            reason=f"Existing declared skill directly transferrable to {target_role}.",
        )
        for s in skills
    ]

    if is_web:
        potential_missing = [
            ("FastAPI & REST APIs", "high", "Core framework for building type-safe asynchronous web services."),
            ("PostgreSQL & SQLAlchemy", "high", "Relational persistence, data integrity constraints, and migrations."),
            ("JWT Auth & Security", "high", "Required for token-based authentication and user session management."),
            ("Docker & Containerization", "medium", "Industry standard for packaging and deploying reproducible services."),
        ]
        # Filter out anything student already knows
        missing_skills = [
            SkillItem(skill=name, priority=prio, reason=desc)
            for name, prio, desc in potential_missing
            if not any(k in name.lower() for k in skills_lower)
        ]
        partial_skills = [
            SkillItem(
                skill="Git & GitHub Team Workflows",
                priority="medium",
                reason="Branch management, pull requests, and resolving merge conflicts.",
            ),
            SkillItem(
                skill="Tailwind CSS & Responsive Design",
                priority="low",
                reason="Designing interfaces that render cleanly on mobile and desktop viewports.",
            ),
        ]
    else:
        potential_missing = [
            ("Pandas & NumPy Data Wrangling", "high", "Tabular data cleaning, transformation, and numerical aggregation."),
            ("Scikit-Learn Machine Learning", "high", "Supervised classification, regression, and cross-validation pipelines."),
            ("SQL Window Functions & Aggregations", "high", "Extracting and shaping analytical datasets from relational databases."),
            ("Model Diagnostics & Validation Metrics", "medium", "Evaluation using ROC-AUC, precision-recall, and error analysis."),
        ]
        missing_skills = [
            SkillItem(skill=name, priority=prio, reason=desc)
            for name, prio, desc in potential_missing
            if not any(k in name.lower() for k in skills_lower)
        ]
        partial_skills = [
            SkillItem(
                skill="Python for Data Structures",
                priority="medium",
                reason="Optimization of algorithmic complexity and vectorization.",
            ),
            SkillItem(
                skill="Data Visualization with Seaborn",
                priority="low",
                reason="Creating insightful diagnostic charts and exploratory figures.",
            ),
        ]

    # Ensure at least 1 missing skill is present
    if not missing_skills:
        missing_skills.append(
            SkillItem(
                skill="Cloud Deployment & CI/CD",
                priority="high",
                reason="Automated continuous integration testing and production container hosting.",
            )
        )

    skill_gaps = SkillGapsAnalysis(
        existing_strengths=existing_strengths,
        missing_skills=missing_skills,
        partial_skills=partial_skills,
    )

    # --- 3. Roadmap Calibration by Year and Existing Skill Depth ---
    is_advanced_student = year >= 3 or len(skills) >= 3

    if is_web:
        if is_advanced_student:
            # Skip basic syntax, start directly at production architecture & integration
            phases = [
                RoadmapPhase(
                    name="Phase 1: REST API Architecture & Persistence",
                    goal="Build production-grade FastAPI services with SQLAlchemy 2.0 and Alembic.",
                    weeks=[1, 2, 3],
                    steps=[
                        RoadmapStep(
                            title="FastAPI Models & Strict Pydantic Validation",
                            description="Design declarative database models, foreign key relationships, and request schemas.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "SQLAlchemy 2.0 DeclarativeBase, Mapped types, and mapped_column",
                                "1-to-many and many-to-many relationships with lazy='selectin' and cascades",
                                "Pydantic v2 BaseModels with Field validation, ConfigDict(from_attributes=True)",
                                "Dependency injection with yield sessions for automatic transaction commit/rollback",
                            ],
                            practice_tasks=[
                                "Problem 1 (Relational Data Layer): Define a Parent-Child relational schema with foreign key cascading and eager-loading query helpers.",
                                "Problem 2 (Request Schema Validation): Build a typed request validator that coerces timestamps and validates strict enum values.",
                            ],
                            verification_check="Run automated unit test verifying that invalid payloads trigger 422 errors and cascades delete child records.",
                        ),
                        RoadmapStep(
                            title="Alembic Migrations & Connection Pooling",
                            description="Configure repeatable schema migrations and resilient database session management.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Alembic environment configuration with target_metadata = Base.metadata",
                                "Auto-generating revision scripts using alembic revision --autogenerate",
                                "Engine connection pooling (pool_size, max_overflow, pool_pre_ping)",
                                "Executing idempotent online and offline database upgrades via alembic upgrade head",
                            ],
                            practice_tasks=[
                                "Problem 1 (Schema Evolution): Add a new column with default value and generate an Alembic migration script; test upgrade and downgrade.",
                                "Problem 2 (Connection Pool Stress): Write an async test asserting engine pool recycles dropped connections cleanly using pool_pre_ping.",
                            ],
                            verification_check="Execute alembic upgrade head on a clean database and verify all tables match the declared schema exactly.",
                        ),
                    ],
                ),
                RoadmapPhase(
                    name="Phase 2: Authentication & Full-Stack Integration",
                    goal="Connect secure Next.js frontend with optimistic UI updates and token auth.",
                    weeks=[4, 5, 6],
                    steps=[
                        RoadmapStep(
                            title="JWT Authentication Flow & Password Hashing",
                            description="Implement bcrypt hashing, Bearer security dependencies, and token expiry validation.",
                            estimated_hours=step_hours,
                            type="project",
                            key_topics=[
                                "Bcrypt password hashing with passlib/hashers and salt rounds",
                                "Generating HS256 signed JWT tokens with expiry (exp) and subject (sub) claims",
                                "FastAPI Security OAuth2PasswordBearer reusable dependency",
                                "HttpOnly cookie or Bearer header storage and token refresh strategy",
                            ],
                            practice_tasks=[
                                "Problem 1 (Token Service): Implement an auth router with /token and /me endpoints enforcing strict role-based access control.",
                                "Problem 2 (Auth Interceptor): Build an HTTP client interceptor that attaches Bearer tokens and handles 401 token expiry by redirecting to login.",
                            ],
                            verification_check="Assert authenticated routes return 401 without Bearer tokens and 200 OK when given valid signed tokens.",
                        ),
                        RoadmapStep(
                            title="Next.js Client State & Optimistic UI",
                            description="Build responsive user interfaces with immediate optimistic feedback and error rollback.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Next.js App Router server vs client component boundary ('use client')",
                                "Optimistic UI state patterns using React useState and useOptimistic",
                                "Handling asynchronous network failures with rollback state",
                                "Toast notifications and accessible loading skeletons",
                            ],
                            practice_tasks=[
                                "Problem 1 (Optimistic Toggle): Implement a task completion toggle that flips instantly in the UI and rolls back if the backend PUT fails.",
                                "Problem 2 (Error Boundary): Wrap dynamic dashboard views in an error boundary that captures API exceptions with a retry CTA.",
                            ],
                            verification_check="Simulate offline network mode in DevTools to confirm optimistic updates rollback and show user error banner.",
                        ),
                    ],
                ),
                RoadmapPhase(
                    name="Phase 3: Automated Testing & Containerized Deployment",
                    goal="Containerize full-stack application and author comprehensive pytest suites.",
                    weeks=[7, 8, 9, 10],
                    steps=[
                        RoadmapStep(
                            title="Automated Test Suite with pytest",
                            description="Author integration tests covering authentication boundaries, relational cascades, and error handling.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "pytest fixtures with isolated in-memory or temporary test SQLite/Postgres databases",
                                "FastAPI TestClient / httpx.AsyncClient integration testing",
                                "Mocking third-party API dependencies using unittest.mock / pytest-mock",
                                "Test coverage thresholds and continuous integration test runners",
                            ],
                            practice_tasks=[
                                "Problem 1 (Integration Suite): Write 5 automated integration tests verifying authentication, invalid inputs, and CRUD persistence.",
                                "Problem 2 (Mock External Service): Mock an external AI service response and assert graceful degradation when the mock fails.",
                            ],
                            verification_check="Execute pytest -v and verify 100% of integration tests pass without touching the production database.",
                        ),
                        RoadmapStep(
                            title="Docker Multi-Stage Build & Production Config",
                            description="Create lightweight production container images and configure environment variable secrets.",
                            estimated_hours=step_hours,
                            type="project",
                            key_topics=[
                                "Docker multi-stage builds separating build dependencies from minimal production runners",
                                "Environment variables security: .env.example templates vs secret injectors",
                                "Uvicorn production execution flags (workers, proxy-headers, timeout-keep-alive)",
                                "Docker Compose orchestration linking frontend, backend API, and database services",
                            ],
                            practice_tasks=[
                                "Problem 1 (Dockerfile Optimization): Author a multi-stage Dockerfile keeping the final backend image under 150MB.",
                                "Problem 2 (Compose Stack): Write a docker-compose.yml file spinning up backend, frontend, and health-check services.",
                            ],
                            verification_check="Run docker compose up --build and confirm all services respond to health check endpoints with HTTP 200.",
                        ),
                    ],
                ),
            ]
        else:
            # Junior / 0 baseline: include foundational phase
            phases = [
                RoadmapPhase(
                    name="Phase 1: Foundations & Core Concepts",
                    goal="Master foundational web protocols, data structures, and basic scripting.",
                    weeks=[1, 2, 3, 4],
                    steps=[
                        RoadmapStep(
                            title="HTTP Protocols & REST Principles",
                            description="Learn HTTP request methods, status codes, headers, and client-server architecture.",
                            estimated_hours=step_hours,
                            type="learn",
                            key_topics=[
                                "HTTP request/response cycle, headers, status codes (2xx, 4xx, 5xx)",
                                "REST architectural constraints and idempotency (GET/PUT vs POST/PATCH)",
                                "JSON serialization and request payload formatting",
                                "CORS policies and security origin headers",
                            ],
                            practice_tasks=[
                                "Problem 1 (HTTP Client Drill): Use curl or fetch() to query a mock public API and parse JSON fields into typed variables.",
                                "Problem 2 (Status Code Handler): Write a request dispatcher function that handles 404, 401, and 500 errors with friendly messages.",
                            ],
                            verification_check="Demonstrate testing GET, POST, and DELETE calls verifying proper response status codes.",
                        ),
                        RoadmapStep(
                            title="Relational Schema Design & SQL Basics",
                            description="Design tables with primary keys, foreign keys, and write foundational SELECT/INSERT queries.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Relational modeling: 1-to-many and many-to-many table relationships",
                                "DDL and constraints: PRIMARY KEY, FOREIGN KEY, NOT NULL, and UNIQUE",
                                "DML queries: SELECT with WHERE, JOIN, ORDER BY, and LIMIT",
                                "Database normalization principles up to Third Normal Form (3NF)",
                            ],
                            practice_tasks=[
                                "Problem 1 (Campus Schema): Write SQL to create 'students', 'courses', and 'enrollments' tables with foreign key cascades.",
                                "Problem 2 (Query Challenge): Write a multi-table INNER JOIN query finding all courses with more than 10 enrolled students.",
                            ],
                            verification_check="Execute the schema script in SQLite and confirm foreign key constraints reject orphaned records.",
                        ),
                    ],
                ),
                RoadmapPhase(
                    name="Phase 2: Backend REST APIs with FastAPI",
                    goal="Build functional API endpoints with request validation and database persistence.",
                    weeks=[5, 6, 7, 8],
                    steps=[
                        RoadmapStep(
                            title="FastAPI Endpoints with Pydantic v2",
                            description="Implement CRUD operations with strict type validation and customized error payloads.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Pydantic v2 schemas: Field validation, EmailStr, and min/max length constraints",
                                "FastAPI path and query parameters with type coercion",
                                "SQLAlchemy ORM models and session management with sessionmaker",
                                "Dependency injection via Depends(get_db) for atomic transactions",
                            ],
                            practice_tasks=[
                                "Problem 1 (CRUD Resource): Build POST, GET, and PATCH endpoints for an 'items' resource with schema validation.",
                                "Problem 2 (Error Boundary): Catch duplicate key violations and return HTTP 409 Conflict with a clean JSON error response.",
                            ],
                            verification_check="Access /docs Swagger UI and execute CRUD actions, confirming all request payloads validate cleanly.",
                        ),
                        RoadmapStep(
                            title="User Authentication with JWT & bcrypt",
                            description="Implement signup and login endpoints returning signed JSON Web Tokens.",
                            estimated_hours=step_hours,
                            type="project",
                            key_topics=[
                                "Password hashing using passlib / bcrypt with random salt rounds",
                                "JWT generation, expiration timestamps (exp claim), and secret signing",
                                "FastAPI OAuth2PasswordBearer dependency for route protection",
                                "Decoding Bearer tokens and loading current authenticated user",
                            ],
                            practice_tasks=[
                                "Problem 1 (Auth Routes): Build POST /auth/signup with bcrypt and POST /auth/login returning access_token.",
                                "Problem 2 (Protected Endpoint): Create GET /users/me that rejects unauthorized requests with HTTP 401 Unauthorized.",
                            ],
                            verification_check="Verify protected routes return 401 without Bearer token and 200 OK with valid signed token.",
                        ),
                    ],
                ),
                RoadmapPhase(
                    name="Phase 3: Frontend Integration & Capstone Project",
                    goal="Deliver a functional end-to-end full stack web application.",
                    weeks=[9, 10, 11, 12],
                    steps=[
                        RoadmapStep(
                            title="Next.js Frontend & Tailwind Layouts",
                            description="Build responsive user interfaces that consume backend APIs and display loaded data.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Next.js App Router: layout.tsx, page.tsx, and client components ('use client')",
                                "Tailwind CSS utility styling: responsive grid, flexbox, and color variables",
                                "Client API service layer with fetch() and JWT authorization headers",
                                "Loading skeletons, error states, and optimistic UI feedback",
                            ],
                            practice_tasks=[
                                "Problem 1 (Auth UI): Create responsive Login and Signup forms with client validation and token storage in localStorage.",
                                "Problem 2 (Data List): Build an interactive dashboard fetching items from your API with real-time checkbox toggling.",
                            ],
                            verification_check="Confirm the Next.js app compiles without TypeScript errors and interacts with the API smoothly.",
                        ),
                        RoadmapStep(
                            title="Portfolio Capstone Assembly",
                            description="Connect frontend and backend, document repository README, and verify error boundaries.",
                            estimated_hours=step_hours,
                            type="project",
                            key_topics=[
                                "End-to-end error handling and graceful fallback states",
                                "Environment variable configuration (.env.example, NEXT_PUBLIC_API_URL)",
                                "Writing an impactful GitHub README with architecture diagrams and feature demos",
                                "Deployment readiness: production build check and Dockerfile configuration",
                            ],
                            practice_tasks=[
                                "Problem 1 (E2E Flow): Test complete user flow from registration to resource creation and step completion.",
                                "Problem 2 (README & Demo): Author a structured README detailing setup instructions, tech stack choices, and screenshots.",
                            ],
                            verification_check="Verify fresh clone setup works end-to-end and production build succeeds with npm run build.",
                        ),
                    ],
                ),
            ]
    else:
        # Data / AI track
        if is_advanced_student:
            phases = [
                RoadmapPhase(
                    name="Phase 1: Advanced Feature Engineering & Pipeline Design",
                    goal="Clean complex datasets and construct reproducible Scikit-Learn transformers.",
                    weeks=[1, 2, 3],
                    steps=[
                        RoadmapStep(
                            title="Vectorized Data Pipelines with Pandas",
                            description="Perform multi-table merges, window transformations, and automated outlier handling.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Vectorized operations with NumPy universal functions (ufuncs)",
                                "Window aggregations and rolling calculations (.rolling(), .expanding())",
                                "MultiIndex data manipulation, pivot tables, and tabular joins",
                                "Outlier detection using Tukey's fences (IQR) and Z-score thresholds",
                            ],
                            practice_tasks=[
                                "Problem 1 (Rolling Metrics): Calculate a 7-day rolling average and exponential moving average for volatile numerical time series.",
                                "Problem 2 (Robust Outlier Pipeline): Build a clean transform pipeline that clips extreme outliers to the 1st and 99th percentiles.",
                            ],
                            verification_check="Verify dataset passes validation asserting zero unexpected NaN values and bounded continuous columns.",
                        ),
                        RoadmapStep(
                            title="Scikit-Learn ColumnTransformer Pipelines",
                            description="Build reproducible preprocessing pipelines combining categorical encodings and scalers.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Pipeline and ColumnTransformer integration in Scikit-Learn",
                                "OneHotEncoder vs OrdinalEncoder with handle_unknown='ignore'",
                                "RobustScaler vs StandardScaler for distributions with outliers",
                                "Custom transformers extending BaseEstimator and TransformerMixin",
                            ],
                            practice_tasks=[
                                "Problem 1 (Preprocessing Pipeline): Construct a ColumnTransformer applying scaling to numerical and encoding to categorical columns.",
                                "Problem 2 (Custom Feature Extractor): Write a custom transformer that extracts cyclical day-of-week sine/cosine features.",
                            ],
                            verification_check="Fit pipeline on training data and transform unseen test data without data leakage errors or shape mismatches.",
                        ),
                    ],
                ),
                RoadmapPhase(
                    name="Phase 2: Supervised Modeling & Rigorous Evaluation",
                    goal="Train benchmark models with cross-validation and diagnose error distributions.",
                    weeks=[4, 5, 6],
                    steps=[
                        RoadmapStep(
                            title="Stratified Cross-Validation & Hyperparameter Tuning",
                            description="Evaluate Random Forest and Gradient Boosted trees using GridSearchCV and ROC-AUC.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "StratifiedKFold vs RepeatedStratifiedKFold for imbalanced targets",
                                "RandomForestClassifier and HistGradientBoostingClassifier tuning",
                                "Hyperparameter search with GridSearchCV and RandomizedSearchCV",
                                "Evaluation metrics: Precision-Recall AUC (PR-AUC), Brier score, and log-loss",
                            ],
                            practice_tasks=[
                                "Problem 1 (GridSearch Benchmark): Tune tree depth and learning rate with 5-fold CV to optimize ROC-AUC on imbalanced data.",
                                "Problem 2 (PR-AUC Curve): Plot precision-recall curves across 3 different models and select the optimal decision threshold.",
                            ],
                            verification_check="Confirm tuned ensemble achieves >= 0.85 ROC-AUC on the held-out test split.",
                        ),
                        RoadmapStep(
                            title="Model Explainability & Feature Importance",
                            description="Analyze feature importance and SHAP summary plots to interpret model predictions.",
                            estimated_hours=step_hours,
                            type="project",
                            key_topics=[
                                "Permutation importance vs Gini impurity importance bias",
                                "SHAP (SHapley Additive exPlanations) values and TreeExplainer",
                                "Generating SHAP summary beeswarm plots and waterfall charts",
                                "Translating mathematical feature importances into actionable domain recommendations",
                            ],
                            practice_tasks=[
                                "Problem 1 (SHAP Waterfall): Compute SHAP values for a single prediction and plot an explanatory waterfall diagram.",
                                "Problem 2 (Global Feature Analysis): Identify the top 5 most influential features and document their impact on prediction risk.",
                            ],
                            verification_check="Export a SHAP summary figure and write a short summary interpreting the primary drivers of predictions.",
                        ),
                    ],
                ),
                RoadmapPhase(
                    name="Phase 3: API Serving & Containerized Inference",
                    goal="Deploy serialized models behind an asynchronous FastAPI prediction endpoint.",
                    weeks=[7, 8, 9, 10],
                    steps=[
                        RoadmapStep(
                            title="FastAPI Inference Microservice",
                            description="Serialize models with Joblib and construct asynchronous endpoints validating input features.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Model persistence with joblib or onnxruntime",
                                "FastAPI asynchronous endpoint design with typed Pydantic payloads",
                                "Batch inference optimization with vectorized DataFrame conversion",
                                "Health check and model metadata endpoints (/health, /metadata)",
                            ],
                            practice_tasks=[
                                "Problem 1 (Prediction Endpoint): Author POST /v1/predict accepting a batch of candidate records and returning probabilities.",
                                "Problem 2 (Input Validation Guards): Add Pydantic validators rejecting out-of-range numerical values before reaching the model.",
                            ],
                            verification_check="Send test batch requests via curl or pytest and assert latency remains under 50ms with HTTP 200.",
                        ),
                        RoadmapStep(
                            title="Containerize ML Service with Docker",
                            description="Package Python dependencies and model artifacts into a portable container image.",
                            estimated_hours=step_hours,
                            type="project",
                            key_topics=[
                                "Writing minimal Dockerfile with python:3.11-slim base",
                                "Separating model weights from container source files",
                                "Uvicorn production execution with non-root user security",
                                "Health checking and memory consumption monitoring in containers",
                            ],
                            practice_tasks=[
                                "Problem 1 (Container Build): Author a Dockerfile packaging FastAPI and Scikit-Learn dependencies into an image < 350MB.",
                                "Problem 2 (Docker Smoke Test): Run container locally and execute curl against the containerized /v1/predict endpoint.",
                            ],
                            verification_check="Run docker run -p 8000:8000 <image> and verify curl http://localhost:8000/health returns status ok.",
                        ),
                    ],
                ),
            ]
        else:
            phases = [
                RoadmapPhase(
                    name="Phase 1: Python Fundamentals & Data Ingestion",
                    goal="Master data manipulation and tabular transformations with Pandas and NumPy.",
                    weeks=[1, 2, 3, 4],
                    steps=[
                        RoadmapStep(
                            title="Data Wrangling with Pandas & NumPy",
                            description="Filter, group, and aggregate tabular datasets, handling missing values and data types.",
                            estimated_hours=step_hours,
                            type="learn",
                            key_topics=[
                                "NumPy n-dimensional arrays, vectorized slicing, and broadcasting",
                                "Pandas DataFrame & Series indexing with .loc[], .iloc[], and boolean masks",
                                "Handling missing values (.isna(), .fillna(), .dropna()) and type casting",
                                "Group aggregations with .groupby(), .agg(), and pivot tables",
                            ],
                            practice_tasks=[
                                "Problem 1 (Attendance Filter): Load a student CSV, filter out records with attendance < 75%, and calculate mean score per branch.",
                                "Problem 2 (Salary Imputation): Detect null values in an employee dataset and impute missing salaries with the median of their job title.",
                            ],
                            verification_check="Verify with df.isnull().sum() that clean datasets have 0 null values across critical target columns.",
                        ),
                        RoadmapStep(
                            title="Exploratory Data Analysis & Visualization",
                            description="Plot distributions, correlations, and categorical breakdowns using Matplotlib and Seaborn.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Histograms and KDE distribution curves with Seaborn (sns.histplot)",
                                "Pairplots and Pearson correlation matrices (df.corr(), sns.heatmap)",
                                "Box plots and interquartile ranges (IQR) to detect numerical outliers",
                                "Formatting charts with titles, custom axes labels, and legend positioning",
                            ],
                            practice_tasks=[
                                "Problem 1 (Distribution Analysis): Plot a histogram and KDE of student GPAs, highlighting the 25th, 50th, and 75th percentiles.",
                                "Problem 2 (Feature Correlation Heatmap): Generate an annotated correlation heatmap between hours studied, attendance, and placement rate.",
                            ],
                            verification_check="Export two publication-ready PNG charts verifying clear titles, readable labels, and absence of visual overlap.",
                        ),
                    ],
                ),
                RoadmapPhase(
                    name="Phase 2: Introductory Machine Learning",
                    goal="Train baseline regression and classification models on structured datasets.",
                    weeks=[5, 6, 7, 8],
                    steps=[
                        RoadmapStep(
                            title="Supervised Classification with Scikit-Learn",
                            description="Train Logistic Regression and Decision Tree classifiers, evaluating confusion matrices.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Scikit-Learn estimator API: fit(), predict(), and predict_proba()",
                                "Train-test splitting with train_test_split(stratify=y, random_state=42)",
                                "LogisticRegression and DecisionTreeClassifier implementations",
                                "Confusion matrix breakdown: True Positives, False Positives, False Negatives",
                            ],
                            practice_tasks=[
                                "Problem 1 (Placement Classifier): Train a Logistic Regression model to predict student placement status with >= 80% baseline accuracy.",
                                "Problem 2 (Confusion Matrix Display): Compute and plot the confusion matrix using ConfusionMatrixDisplay to identify false positive rates.",
                            ],
                            verification_check="Print a Scikit-Learn classification_report displaying precision, recall, and macro F1 scores.",
                        ),
                        RoadmapStep(
                            title="Model Validation & Metrics",
                            description="Implement train-test splits and compute accuracy, precision, recall, and F1 scores.",
                            estimated_hours=step_hours,
                            type="project",
                            key_topics=[
                                "Diagnosing overfitting vs underfitting using training and testing score gaps",
                                "K-Fold Cross-Validation with cross_val_score(cv=5)",
                                "Classification vs regression evaluation: ROC-AUC score, MSE, and R2 score",
                                "Feature scaling with StandardScaler to prevent feature magnitude bias",
                            ],
                            practice_tasks=[
                                "Problem 1 (5-Fold Cross Validation): Evaluate a Decision Tree classifier using 5-fold CV and record mean score and variance.",
                                "Problem 2 (Scaler Impact Benchmark): Train two identical logistic regression models with and without StandardScaler and compare convergence.",
                            ],
                            verification_check="Verify that 5-fold cross validation score variance remains under +/- 0.05 across all folds.",
                        ),
                    ],
                ),
                RoadmapPhase(
                    name="Phase 3: Practical Application & Prediction API",
                    goal="Expose trained model predictions through a lightweight API.",
                    weeks=[9, 10, 11, 12],
                    steps=[
                        RoadmapStep(
                            title="FastAPI Prediction Endpoint",
                            description="Build a REST API endpoint that accepts JSON features and returns model predictions.",
                            estimated_hours=step_hours,
                            type="practice",
                            key_topics=[
                                "Model serialization with joblib.dump() and joblib.load()",
                                "Pydantic v2 input schema validation for feature payloads",
                                "FastAPI POST /predict endpoint computing in-memory inferences",
                                "Returning structured JSON with prediction label and confidence probability",
                            ],
                            practice_tasks=[
                                "Problem 1 (Inference Route): Build POST /predict taking student profile metrics and returning probability of placement.",
                                "Problem 2 (Input Boundary Validation): Enforce strict bounds (e.g. CGPA between 0.0 and 10.0), returning HTTP 422 on invalid inputs.",
                            ],
                            verification_check="Test the endpoint via Swagger UI (/docs) and verify 200 OK responses with confidence probabilities.",
                        ),
                        RoadmapStep(
                            title="Final Portfolio Notebook & Repository",
                            description="Document analytical methodology, model validation charts, and setup instructions.",
                            estimated_hours=step_hours,
                            type="project",
                            key_topics=[
                                "Packaging pipeline into a clean main.py script and requirements.txt",
                                "Writing an engineering-grade README with methodology, metrics, and architecture diagrams",
                                "Version controlling dataset transformations and model checkpoints with Git",
                                "Code quality: adhering to PEP 8 style standards and modular helper functions",
                            ],
                            practice_tasks=[
                                "Problem 1 (Modular Pipeline Refactor): Extract data loading, preprocessing, and model inference into clean reusable Python functions.",
                                "Problem 2 (Portfolio README): Write a GitHub README documenting installation, sample curl commands, and model performance metrics.",
                            ],
                            verification_check="Confirm a peer can clone your repo and run 'pip install -r requirements.txt && python main.py' without errors.",
                        ),
                    ],
                ),
            ]

    total_weeks = sum(len(p.weeks) for p in phases)
    starting_notice = (
        f"Calibrated for Year {year} with advanced starting phase."
        if is_advanced_student
        else f"Calibrated for Year {year} with foundational pacing."
    )

    roadmap = Roadmap(
        summary=(
            f"Curated standard curriculum for {target_role} ({hours_per_week} hrs/week). "
            f"{starting_notice} Designed for {course} students at {college}."
        ),
        total_weeks=total_weeks,
        phases=phases,
    )

    # --- 4. Project Suggestions ---
    if is_web:
        projects = [
            ProjectIdea(
                title="Campus Resource Exchange Platform",
                problem_statement="Students struggle to track and borrow shared lab equipment and textbooks efficiently.",
                real_world_use_case="Campus peer-to-peer equipment reservation system with conflicting schedule validation.",
                required_skills=["FastAPI", "SQLAlchemy", "PostgreSQL", "Next.js"],
                suggested_stack=["FastAPI", "SQLite", "Next.js 14", "Tailwind CSS"],
                key_features=[
                    "User authentication with campus email domain validation",
                    "Item catalog with reservation calendar and availability checking",
                    "Overlapping booking prevention using relational constraints",
                    "Admin review dashboard with reservation approval actions",
                ],
                milestones=[
                    "Design relational schema and verify Alembic migrations",
                    "Build validated REST endpoints for reservation transactions",
                    "Create responsive Next.js reservation interface",
                    "Author pytest integration tests for booking conflict detection",
                ],
                why_resume_worthy="Demonstrates production full-stack engineering with relational constraints and clean validation.",
            ),
            ProjectIdea(
                title="Distributed Background Task Dispatcher",
                problem_statement="Web services freeze when executing heavy jobs like PDF report generation synchronously.",
                real_world_use_case="Asynchronous task processing engine with exponential backoff retries and status telemetry.",
                required_skills=["Python", "FastAPI", "Asynchronous Tasks", "Pydantic"],
                suggested_stack=["Python 3.11+", "FastAPI", "In-Memory Queue", "Docker"],
                key_features=[
                    "Instant task submission returning unique tracking correlation IDs",
                    "Worker execution loop with simulated exponential backoff retries",
                    "Status inspection endpoint returning progress percentages",
                    "Dead-letter storage for unrecoverable task payloads",
                ],
                milestones=[
                    "Implement queue worker loop and retry failure handler",
                    "Create task enqueueing and status polling REST endpoints",
                    "Build lightweight monitoring dashboard displaying queue depth",
                    "Write automated test suite verifying retry scheduling",
                ],
                why_resume_worthy="Signals understanding of distributed concurrency, resilient background tasks, and decoupling.",
            ),
            ProjectIdea(
                title="Placement Eligibility & Resume Audit API",
                problem_statement="Placement cells spend days manually verifying student skill criteria against hiring rubrics.",
                real_world_use_case="Automated placement screening engine parsing academic profiles and identifying missing prerequisites.",
                required_skills=["FastAPI", "Pydantic v2", "Regex", "SQLAlchemy"],
                suggested_stack=["FastAPI", "Pydantic", "SQLite"],
                key_features=[
                    "Student profile and placement rubric JSON payload validation",
                    "Deterministic skill overlap scoring and missing prerequisite audit",
                    "Cohort analytics report generation in structured JSON format",
                    "Historical drive eligibility tracking with role requirements",
                ],
                milestones=[
                    "Design strict Pydantic schemas for rubrics and candidate profiles",
                    "Build comparison engine calculating coverage metrics",
                    "Develop REST endpoints for single and batch candidate analysis",
                    "Author tests ensuring deterministic scoring on edge cases",
                ],
                why_resume_worthy="Proves ability to build domain-specific internal tooling, rigorous validation, and analytical APIs.",
            ),
        ]
    else:
        projects = [
            ProjectIdea(
                title="Placement Trend Predictive Analytics Engine",
                problem_statement="Colleges lack quantitative insights into which student capabilities correlate with placement offers.",
                real_world_use_case="University analytics department forecasts placement outcomes to prioritize targeted student coaching.",
                required_skills=["Python", "Pandas", "Scikit-Learn", "FastAPI"],
                suggested_stack=["Python 3.11+", "Pandas", "Scikit-Learn", "FastAPI"],
                key_features=[
                    "Historical placement dataset preprocessing and categorical encoding",
                    "Stratified cross-validation comparing logistic regression and tree ensembles",
                    "Feature correlation matrix identifying top hiring indicators",
                    "REST prediction endpoint returning placement probability scores",
                ],
                milestones=[
                    "Clean raw academic dataset and handle missing values",
                    "Engineer composite performance features and scale numeric inputs",
                    "Train Scikit-Learn classification pipelines with cross-validation",
                    "Deploy FastAPI inference endpoint with Pydantic request validation",
                ],
                why_resume_worthy="Demonstrates practical statistical modeling, feature engineering discipline, and API deployment.",
            ),
            ProjectIdea(
                title="Lecture Notes Grounded RAG Assistant",
                problem_statement="Students struggle to locate precise definitions across hundreds of pages of lecture slides.",
                real_world_use_case="Grounded question-answering assistant retrieving exact slide citations for exam preparation.",
                required_skills=["Python", "Vector Embeddings", "FastAPI", "Chunking"],
                suggested_stack=["Python 3.11+", "FastAPI", "In-Memory Vector Index"],
                key_features=[
                    "Document text chunking with sliding character overlap",
                    "Dense vector embedding generation and cosine similarity search",
                    "Citation-backed retrieval payload returning exact text passages",
                    "Query latency telemetry and top-k confidence scoring",
                ],
                milestones=[
                    "Build text parsing pipeline and chunking utility",
                    "Implement similarity search retriever with ranking thresholds",
                    "Wrap retrieval pipeline in an asynchronous FastAPI service",
                    "Write automated tests verifying citation accuracy",
                ],
                why_resume_worthy="Showcases modern AI engineering competence, vector indexing, and grounded retrieval design.",
            ),
            ProjectIdea(
                title="Campus Transport Hourly Demand Forecaster",
                problem_statement="College transit shuttles suffer from overcrowding due to static departure schedules.",
                real_world_use_case="Transit administrators dynamically schedule buses based on forecasted hourly rider volume.",
                required_skills=["Time-Series Analysis", "Pandas", "Scikit-Learn", "FastAPI"],
                suggested_stack=["Python 3.11+", "Pandas", "Scikit-Learn", "FastAPI"],
                key_features=[
                    "Temporal feature engineering (hour of day, weekday, exam flags)",
                    "Regression model predicting passenger demand across routes",
                    "Peak volume threshold alert generation",
                    "REST endpoint serving 4-hour forward passenger predictions",
                ],
                milestones=[
                    "Synthesize sensor passenger log data with cyclical timestamps",
                    "Engineer lag and rolling statistical features with Pandas",
                    "Train gradient boosted regression forecaster evaluating RMSE",
                    "Construct FastAPI service serving forecast distributions",
                ],
                why_resume_worthy="Proves time-series data processing, operational analytics, and production deployment.",
            ),
        ]

    return PlanResult(
        roles_analysis=roles_analysis,
        skill_gaps=skill_gaps,
        roadmap=roadmap,
        projects=ProjectSuggestions(projects=projects),
    )
