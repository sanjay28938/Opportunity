"""Offline Mock AI Plan Generator for OpportunityAI development mode.

Generates realistic, tailored career plans using the student's real profile
(target_role, skills, hours_per_week, course, year) without calling the Gemini API.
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


def generate_mock_plan(profile_data: dict[str, Any]) -> PlanResult:
    """Constructs a realistic, customized PlanResult from the student's profile."""
    target_role = profile_data.get("target_role", "Web Developer")
    skills = profile_data.get("skills", [])
    interests = profile_data.get("interests", [])
    hours_per_week = profile_data.get("hours_per_week", 15)
    course = profile_data.get("course", "B.Tech CSE")
    year_of_study = profile_data.get("year_of_study", 3)
    college = profile_data.get("college_name", "Engineering College")
    short_goal = profile_data.get("short_goal") or f"Secure a junior role in {target_role}."

    is_web = target_role == "Web Developer"

    # 1. Best-Fit Roles Analysis
    if is_web:
        web_fit: FitLevel = "high" if len(skills) >= 2 else "medium"
        data_fit: FitLevel = "medium" if any("python" in s.lower() for s in skills) else "low"
        
        web_reasons = [
            f"Strong alignment with stated career goal for {target_role}.",
            f"Current academic standing ({course}, Year {year_of_study}) provides sufficient foundation for web application architecture.",
            f"Existing skills ({', '.join(skills) if skills else 'general engineering'}) provide a solid launchpad for full-stack workflows.",
        ]
        web_strengths = skills if skills else ["Logical problem solving", "Foundational programming concepts"]

        data_reasons = [
            "Viable secondary track, though requires significant mathematical and statistical preparation.",
            "Would need to build data manipulation pipelines before progressing to production models.",
        ]
        data_strengths = ["Structured thinking", "Engineering fundamentals"]
    else:
        data_fit = "high" if any("python" in s.lower() or "sql" in s.lower() for s in skills) else "medium"
        web_fit = "medium" if any("js" in s.lower() or "html" in s.lower() for s in skills) else "low"

        data_reasons = [
            f"Direct match for stated specialization in {target_role}.",
            f"Background in {course} enables rapid mastery of algorithmic data pipelines.",
            f"Familiarity with {', '.join(skills) if skills else 'engineering logic'} provides immediate leverage for data workflows.",
        ]
        data_strengths = skills if skills else ["Analytical reasoning", "Mathematical aptitude"]

        web_reasons = [
            "Complementary skill set for presenting data insights via interactive web interfaces.",
            "Requires learning modern component hierarchies, state management, and HTTP protocols.",
        ]
        web_strengths = ["Problem decomposition", "Software architecture curiosity"]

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

    # 2. Skill Gaps Analysis
    existing_strengths: list[SkillItem] = []
    for s in skills:
        existing_strengths.append(
            SkillItem(
                skill=s,
                priority="medium",
                reason=f"Existing capability providing direct leverage for junior {target_role} responsibilities.",
            )
        )

    if is_web:
        missing_skills = [
            SkillItem(
                skill="FastAPI & REST Architecture",
                priority="high",
                reason="Standard framework for high-throughput, asynchronous backend API development.",
            ),
            SkillItem(
                skill="SQLAlchemy 2.0 & PostgreSQL",
                priority="high",
                reason="Essential for production relational database modeling, transactions, and migrations.",
            ),
            SkillItem(
                skill="JWT Authentication & Security",
                priority="high",
                reason="Required for role-based access control, secure credential hashing, and token lifecycles.",
            ),
            SkillItem(
                skill="Docker & Containerization",
                priority="medium",
                reason="Standardizes service runtime environments across local development and cloud deployments.",
            ),
        ]
        partial_skills = [
            SkillItem(
                skill="Git & Collaborative Workflows",
                priority="medium",
                reason="Needs experience with feature branching, PR reviews, and merge conflict resolution.",
            ),
            SkillItem(
                skill="Responsive UI with Tailwind CSS",
                priority="low",
                reason="Needs production polish across mobile, tablet, and desktop viewports.",
            ),
        ]
    else:
        missing_skills = [
            SkillItem(
                skill="Pandas & NumPy Data Wrangling",
                priority="high",
                reason="Foundational libraries for tabular data cleaning, transformation, and feature engineering.",
            ),
            SkillItem(
                skill="Scikit-Learn ML Pipelines",
                priority="high",
                reason="Standard library for supervised regression, classification, and cross-validation workflows.",
            ),
            SkillItem(
                skill="SQL Aggregations & Window Functions",
                priority="high",
                reason="Critical for querying, grouping, and transforming analytical datasets from relational databases.",
            ),
            SkillItem(
                skill="Model Evaluation & Metrics",
                priority="medium",
                reason="Essential for diagnosing model bias, variance, precision-recall trade-offs, and ROC-AUC curves.",
            ),
        ]
        partial_skills = [
            SkillItem(
                skill="Python for Data Structures",
                priority="medium",
                reason="Needs deeper mastery of vectorization, generators, and algorithmic complexity.",
            ),
            SkillItem(
                skill="Data Visualization (Matplotlib & Seaborn)",
                priority="low",
                reason="Important for communicating exploratory findings and model diagnostic plots.",
            ),
        ]

    skill_gaps = SkillGapsAnalysis(
        existing_strengths=existing_strengths,
        missing_skills=missing_skills,
        partial_skills=partial_skills,
    )

    # 3. Roadmap Generation (paced by hours_per_week)
    step_hrs = max(2, min(8, hours_per_week // 2))

    if is_web:
        phases = [
            RoadmapPhase(
                name="Phase 1: Backend Foundations & REST API Architecture",
                goal="Construct a production-grade REST API with FastAPI, Pydantic v2, and relational persistence.",
                weeks=[1, 2, 3, 4],
                steps=[
                    RoadmapStep(
                        title="Design Data Models with SQLAlchemy & Alembic",
                        description="Implement mapped declarative models with SQLite/PostgreSQL foreign keys and manage schema migrations via Alembic.",
                        estimated_hours=step_hrs,
                        type="learn",
                        key_topics=[
                            "SQLAlchemy 2.0 DeclarativeBase, Mapped types, and mapped_column",
                            "Defining foreign keys, relationships, and ondelete='CASCADE'",
                            "Alembic migration lifecycle: revision --autogenerate and upgrade head",
                            "Configuring SQLite PRAGMA foreign_keys=ON and connection pooling",
                        ],
                        practice_tasks=[
                            "Problem 1 (User Profile Schema): Design User and Profile tables with a 1-to-1 relationship enforcing unique emails.",
                            "Problem 2 (Migration Script): Write an Alembic migration adding an indexed 'status' enum column to the tasks table.",
                        ],
                        verification_check="Run alembic upgrade head and verify schema tables are created with proper indices.",
                    ),
                    RoadmapStep(
                        title="Implement Validated REST Endpoints",
                        description="Build CRUD endpoints in FastAPI utilizing Pydantic v2 schemas for strict request validation and error responses.",
                        estimated_hours=step_hrs,
                        type="practice",
                        key_topics=[
                            "Pydantic v2 BaseModels with Field constraints and ConfigDict(from_attributes=True)",
                            "FastAPI APIRouter modular routing with response_model and status codes",
                            "Handling HTTPException and returning consistent RFC 7807 error envelopes",
                            "Session injection using FastAPI Depends(get_db) with contextmanager cleanup",
                        ],
                        practice_tasks=[
                            "Problem 1 (Item CRUD Router): Implement GET, POST, and DELETE routes for an inventory item with pagination.",
                            "Problem 2 (Validation Handler): Validate request payloads with min length >= 3, returning HTTP 422 with field paths on error.",
                        ],
                        verification_check="Send valid and invalid test payloads via Swagger UI (/docs) and verify expected status codes.",
                    ),
                    RoadmapStep(
                        title="Integrate Password Hashing & JWT Authentication",
                        description="Secure endpoints using bcrypt password hashing and Bearer token dependencies with expiration enforcement.",
                        estimated_hours=step_hrs,
                        type="project",
                        key_topics=[
                            "Password security: bcrypt 12 salt rounds with passlib CryptContext",
                            "JWT token generation: HS256 algorithm, payload claims, and UTC expiry",
                            "OAuth2PasswordBearer dependency for extracting Authorization Bearer tokens",
                            "Token decoding, user lookup, and inactive account rejection",
                        ],
                        practice_tasks=[
                            "Problem 1 (Auth Service): Write hash_password and verify_password utility functions with bcrypt.",
                            "Problem 2 (Protected Route): Create a /me endpoint that decodes JWT claims and returns current user details.",
                        ],
                        verification_check="Verify protected routes reject requests without a Bearer token with HTTP 401 Unauthorized.",
                    ),
                ],
            ),
            RoadmapPhase(
                name="Phase 2: Full-Stack Integration & Client State",
                goal="Connect Next.js frontend with backend APIs, handling optimistic state and error handling.",
                weeks=[5, 6, 7],
                steps=[
                    RoadmapStep(
                        title="Build Responsive Next.js UI with Tailwind CSS",
                        description="Create responsive layouts, form validations, and navigation components following modern accessibility conventions.",
                        estimated_hours=step_hrs,
                        type="learn",
                        key_topics=[
                            "Next.js App Router structure: app/(auth)/ layout and page hierarchies",
                            "Tailwind CSS responsive design: mobile-first flexbox and grid utilities",
                            "Controlled form components in React with useState and error banners",
                            "Loading spinners, disabled submit states, and optimistic visual feedback",
                        ],
                        practice_tasks=[
                            "Problem 1 (Signup Component): Build a responsive sign-up form with password confirmation and inline validation.",
                            "Problem 2 (Status Banner): Create an alert banner component supporting success, warning, and error variants.",
                        ],
                        verification_check="Inspect layout responsiveness across mobile (375px) and desktop (1280px) breakpoints.",
                    ),
                    RoadmapStep(
                        title="Implement Client-Side Auth Session & Optimistic Updates",
                        description="Store tokens securely, manage authenticated fetch wrappers, and implement optimistic toggling with safe rollback on error.",
                        estimated_hours=step_hrs,
                        type="practice",
                        key_topics=[
                            "JWT token persistence: localStorage vs HttpOnly cookies tradeoffs",
                            "Centralized API client module with automatic Bearer header attachment",
                            "Optimistic UI updates: toggling state immediately and reverting on network failure",
                            "Client-side route guards redirecting unauthenticated users to /login",
                        ],
                        practice_tasks=[
                            "Problem 1 (Fetch Wrapper): Author a typed apiRequest helper that automatically handles JSON bodies and auth headers.",
                            "Problem 2 (Optimistic Toggle): Implement instant checkbox check state with rollback if the PATCH call fails.",
                        ],
                        verification_check="Simulate offline network mode and verify toggled checkboxes revert cleanly with error alerts.",
                    ),
                ],
            ),
            RoadmapPhase(
                name="Phase 3: Testing, Deployment & Capstone",
                goal="Containerize application, author automated integration test suites, and deploy live.",
                weeks=[8, 9, 10],
                steps=[
                    RoadmapStep(
                        title="Author Automated Test Suites with pytest",
                        description="Write comprehensive pytest suites covering authentication boundaries, relational joins, and edge-case validation.",
                        estimated_hours=step_hrs,
                        type="practice",
                        key_topics=[
                            "pytest test fixtures and TestClient dependency overrides",
                            "In-memory SQLite test databases guaranteeing total production isolation",
                            "Testing edge cases: expired tokens, duplicate signups, and SQL injection safety",
                            "Measuring code test coverage with pytest-cov",
                        ],
                        practice_tasks=[
                            "Problem 1 (Auth Test Suite): Write tests for signup, login with invalid password, and token verification.",
                            "Problem 2 (Data Isolation Test): Verify that User A cannot read or modify resources belonging to User B.",
                        ],
                        verification_check="Run pytest -v in terminal and verify 100% test pass rate with zero flaky tests.",
                    ),
                    RoadmapStep(
                        title="Containerize & Deploy with Docker",
                        description="Author multi-stage Dockerfiles for backend and frontend, configuring environment variables and CORS headers.",
                        estimated_hours=step_hrs,
                        type="project",
                        key_topics=[
                            "Multi-stage Dockerfile architecture for lean production images",
                            "Managing environment secrets without leaking API keys into image layers",
                            "FastAPI production server configuration with Gunicorn / Uvicorn workers",
                            "Configuring production CORS origins and reverse proxy forwarding",
                        ],
                        practice_tasks=[
                            "Problem 1 (Backend Dockerfile): Create a lightweight python:3.11-slim Dockerfile with non-root user execution.",
                            "Problem 2 (Compose Setup): Write a docker-compose.yml orchestrating the FastAPI backend and Next.js frontend.",
                        ],
                        verification_check="Build and launch containers with docker-compose up and verify app loads on localhost.",
                    ),
                ],
            ),
        ]
    else:
        phases = [
            RoadmapPhase(
                name="Phase 1: Exploratory Data Analysis & Analytical SQL",
                goal="Ingest, clean, and analyze complex tabular datasets using Pandas, NumPy, and SQL.",
                weeks=[1, 2, 3, 4],
                steps=[
                    RoadmapStep(
                        title="Master Vectorized Operations with Pandas & NumPy",
                        description="Perform data reshaping, multi-index aggregations, missing-value imputation, and type normalization on raw datasets.",
                        estimated_hours=step_hrs,
                        type="learn",
                        key_topics=[
                            "NumPy vectorized operations and memory-efficient array representations",
                            "Pandas groupby(), agg(), and transform() for window aggregations",
                            "Data cleaning: handling missing values (.fillna, .dropna) and string sanitization",
                            "Exploratory plots with Seaborn and correlation matrix interpretation",
                        ],
                        practice_tasks=[
                            "Problem 1 (Data Imputation): Clean a raw tabular dataset with 15% missing values using category-based median imputation.",
                            "Problem 2 (Cohort Aggregations): Calculate rolling 7-day average user activity using Pandas rolling() and groupby().",
                        ],
                        verification_check="Verify summary statistics df.describe() confirm complete data sanitization with zero residual nulls.",
                    ),
                    RoadmapStep(
                        title="Complex Analytical SQL Queries",
                        description="Write SQL window functions, CTEs, and multi-table joins to compute cohort analytics and retention metrics.",
                        estimated_hours=step_hrs,
                        type="practice",
                        key_topics=[
                            "Window functions: ROW_NUMBER(), RANK(), DENSE_RANK(), and LAG()/LEAD()",
                            "Common Table Expressions (WITH clauses) for readable query decomposition",
                            "Multi-table joins, cross joins, and self joins for relational analytics",
                            "Indexing strategies and EXPLAIN QUERY PLAN query optimization",
                        ],
                        practice_tasks=[
                            "Problem 1 (Top-K Query): Write a query finding the top 3 highest-scoring students in each department using DENSE_RANK().",
                            "Problem 2 (Retention Metric): Write a CTE computing month-over-month active student retention rates.",
                        ],
                        verification_check="Execute queries against sample SQLite database and verify returned result sets match manual calculation.",
                    ),
                ],
            ),
            RoadmapPhase(
                name="Phase 2: Supervised Machine Learning Pipelines",
                goal="Construct end-to-end ML training pipelines with feature engineering and cross-validation.",
                weeks=[5, 6, 7],
                steps=[
                    RoadmapStep(
                        title="Feature Engineering & Data Preprocessing Pipelines",
                        description="Build Scikit-Learn ColumnTransformer pipelines for one-hot encoding, standard scaling, and target encoding.",
                        estimated_hours=step_hrs,
                        type="learn",
                        key_topics=[
                            "Scikit-Learn Pipeline and ColumnTransformer modular architecture",
                            "Handling categorical features: OneHotEncoder vs OrdinalEncoder",
                            "Numerical feature preprocessing: StandardScaler, RobustScaler, and SimpleImputer",
                            "Preventing data leakage between training and validation splits",
                        ],
                        practice_tasks=[
                            "Problem 1 (Preprocess Pipeline): Build a ColumnTransformer transforming numeric and categorical features together.",
                            "Problem 2 (Custom Transformer): Author a custom Scikit-Learn transformer that extracts domain features from datetime columns.",
                        ],
                        verification_check="Ensure fit_transform(X_train) and transform(X_test) run without feature shape mismatches.",
                    ),
                    RoadmapStep(
                        title="Train Regression & Classification Benchmarks",
                        description="Train Random Forest, XGBoost, and Logistic Regression models with rigorous stratified k-fold cross-validation.",
                        estimated_hours=step_hrs,
                        type="practice",
                        key_topics=[
                            "Supervised algorithms: Logistic Regression, Random Forest, and Gradient Boosted trees",
                            "Stratified K-Fold cross-validation with train_test_split",
                            "Hyperparameter tuning using GridSearchCV and RandomizedSearchCV",
                            "Diagnosing high bias vs high variance learning curves",
                        ],
                        practice_tasks=[
                            "Problem 1 (Model Benchmark): Train three distinct classifier algorithms on the same dataset and compare ROC-AUC scores.",
                            "Problem 2 (GridSearch): Optimize n_estimators and max_depth of a Random Forest using 5-fold cross-validation.",
                        ],
                        verification_check="Generate a classification_report confirming precision and recall balance on held-out test data.",
                    ),
                ],
            ),
            RoadmapPhase(
                name="Phase 3: Model Evaluation, API Serving & Deployment",
                goal="Deploy machine learning models behind a FastAPI prediction endpoint with automated validation.",
                weeks=[8, 9, 10],
                steps=[
                    RoadmapStep(
                        title="Model Diagnostic Evaluation & Error Analysis",
                        description="Evaluate models using ROC-AUC, Precision-Recall curves, confusion matrices, and SHAP explainability values.",
                        estimated_hours=step_hrs,
                        type="practice",
                        key_topics=[
                            "Precision-Recall vs ROC-AUC evaluation under imbalanced class scenarios",
                            "Confusion matrix diagnostics: minimizing costly false positives",
                            "Feature importance visualization and SHAP value explainability",
                            "Model artifact serialization with Joblib including version tags",
                        ],
                        practice_tasks=[
                            "Problem 1 (Threshold Tuning): Adjust classification probability threshold from 0.5 to 0.7 to maximize recall.",
                            "Problem 2 (Model Packaging): Serialize the best pipeline and preprocessing transformer with joblib.dump.",
                        ],
                        verification_check="Verify loaded model artifact achieves identical test predictions to the in-memory trained model.",
                    ),
                    RoadmapStep(
                        title="Serve Inference API with FastAPI & Docker",
                        description="Serialize trained pipelines with Joblib and deploy an asynchronous FastAPI prediction endpoint inside Docker.",
                        estimated_hours=step_hrs,
                        type="project",
                        key_topics=[
                            "FastAPI prediction endpoint consuming JSON payloads and returning probabilities",
                            "Pydantic v2 input feature validation with strict boundary checks",
                            "Inference latency optimization and loading models into application lifespan",
                            "Containerizing Python ML dependencies into a portable Docker image",
                        ],
                        practice_tasks=[
                            "Problem 1 (Prediction Service): Build POST /predict endpoint loading Joblib pipeline and returning class predictions.",
                            "Problem 2 (Error Boundary): Return 422 Unprocessable Entity with descriptive error if feature values exceed realistic ranges.",
                        ],
                        verification_check="Send test inference payload with curl and verify 200 OK response with prediction label and latency under 100ms.",
                    ),
                ],
            ),
        ]

    roadmap = Roadmap(
        summary=(
            f"Tailored 10-week technical curriculum designed for {course} (Year {year_of_study}) at {college}. "
            f"Calibrated for {hours_per_week} hours per week to achieve production competence in {target_role}."
        ),
        total_weeks=10,
        phases=phases,
    )

    # 4. Resume-Worthy Project Concepts (Tailored to role)
    if is_web:
        projects = [
            ProjectIdea(
                title="Campus Resource Exchange & Reservation Hub",
                problem_statement="College lab hardware and peer textbook sharing suffers from lack of accountability and booking conflicts.",
                real_world_use_case="Campus students and lab managers coordinate equipment reservations with concurrency conflict detection.",
                required_skills=["FastAPI", "PostgreSQL", "SQLAlchemy", "JWT Security", "Next.js"],
                suggested_stack=["FastAPI", "SQLite/PostgreSQL", "Next.js 14", "Tailwind CSS"],
                key_features=[
                    "Bearer token authentication with student domain verification",
                    "Overlapping reservation validation with relational database constraints",
                    "Item availability timeline and status transition lifecycle",
                    "Admin review dashboard with audit logs",
                ],
                milestones=[
                    "Design relational schema and verify Alembic migrations",
                    "Build validated REST endpoints for reservation transactions",
                    "Develop responsive Next.js reservation calendar and booking modal",
                    "Author pytest test suite for double-booking race condition prevention",
                ],
                why_resume_worthy="Demonstrates mastery over concurrent booking logic, transaction isolation, and secure full-stack delivery.",
            ),
            ProjectIdea(
                title="Distributed Background Task & Webhook Dispatcher",
                problem_statement="Monolithic web apps freeze when handling long-running exports, file conversions, or webhook retries synchronously.",
                real_world_use_case="Engineering teams offload non-blocking tasks to asynchronous workers with exponential backoff retries.",
                required_skills=["Python", "FastAPI", "Asynchronous Programming", "Job Queues", "Pydantic"],
                suggested_stack=["Python 3.11+", "FastAPI", "In-Memory/Redis Queue", "Docker"],
                key_features=[
                    "Asynchronous task submission with instant correlation ID receipt",
                    "Dead-letter queue for failed webhook attempts with exponential backoff",
                    "Real-time task status polling endpoint and WebSocket completion ping",
                    "CLI telemetry monitor displaying throughput and worker health",
                ],
                milestones=[
                    "Implement queue worker loop with retry delay logic",
                    "Build task enqueueing and status inspection API endpoints",
                    "Construct interactive frontend dashboard displaying active workers",
                    "Package entire service into multi-container Docker Compose setup",
                ],
                why_resume_worthy="Proves understanding of distributed system fault tolerance, asynchronous concurrency, and background processing.",
            ),
            ProjectIdea(
                title="Automated Placement Rubric & Resume Matcher API",
                problem_statement="Campus placement coordinators struggle to screen hundreds of student resumes against specific company job descriptions.",
                real_world_use_case="Placement cells analyze cohort eligibility and identify exact missing skills before drive deadlines.",
                required_skills=["FastAPI", "Regex & Text Extraction", "Pydantic v2", "SQLAlchemy"],
                suggested_stack=["FastAPI", "PyPDF", "Pydantic", "SQLite"],
                key_features=[
                    "PDF resume parsing and structured entity extraction",
                    "Job description keyword rubric comparator with coverage scoring",
                    "Deterministic missing prerequisite report generation",
                    "Bulk export of qualified candidates in CSV/JSON format",
                ],
                milestones=[
                    "Implement text normalization and skill dictionary matcher",
                    "Create upload API endpoint supporting multi-part PDF payloads",
                    "Develop rubric match scoring engine with breakdown metrics",
                    "Write integration tests validating parser robustness against malformed PDFs",
                ],
                why_resume_worthy="Showcases data validation, document parsing, domain business logic, and high-utility internal tooling.",
            ),
        ]
    else:
        projects = [
            ProjectIdea(
                title="Campus Placement Predictive Analytics Engine",
                problem_statement="College placement departments lack data-driven insight into which academic and project metrics correlate with hiring success.",
                real_world_use_case="University analytics cell forecasts placement trends and flags at-risk students for early mentoring.",
                required_skills=["Python", "Pandas", "Scikit-Learn", "FastAPI", "Matplotlib"],
                suggested_stack=["Python 3.11+", "Pandas", "Scikit-Learn", "FastAPI", "Seaborn"],
                key_features=[
                    "Historical placement dataset cleaning and categorical feature encoding",
                    "Stratified cross-validation comparing Random Forest and Gradient Boosting",
                    "Feature importance analysis identifying top predictive hiring indicators",
                    "Interactive REST endpoint serving real-time probability estimates",
                ],
                milestones=[
                    "Perform exploratory data analysis and generate correlation heatmap",
                    "Build Scikit-Learn pipeline with OneHotEncoder and StandardScaler",
                    "Tune model hyperparameters with GridSearchCV and evaluate ROC-AUC",
                    "Deploy model inference behind an asynchronous FastAPI endpoint",
                ],
                why_resume_worthy="Demonstrates rigorous statistical modeling, cross-validation discipline, and practical API deployment.",
            ),
            ProjectIdea(
                title="Academic Notes RAG (Retrieval-Augmented) Knowledge Assistant",
                problem_statement="Students struggle to locate specific mathematical theorems and algorithms scattered across semester lecture notes.",
                real_world_use_case="Campus learners query their course syllabus and receive grounded citations directly from lecture slides.",
                required_skills=["Python", "Vector Embeddings", "FastAPI", "Document Chunking"],
                suggested_stack=["Python 3.11+", "FastAPI", "ChromaDB/In-Memory Vector", "Sentence-Transformers"],
                key_features=[
                    "Semantic document chunking with overlap for PDF course materials",
                    "Local vector embedding generation and cosine similarity indexing",
                    "Context-augmented answer retrieval with exact page citations",
                    "Query telemetry tracking query latency and retrieval relevance",
                ],
                milestones=[
                    "Build PDF ingestion pipeline and recursive text splitter",
                    "Generate and store dense embeddings in a local vector database",
                    "Implement similarity search retriever with top-k thresholding",
                    "Wrap retrieval pipeline in a clean FastAPI service with response schemas",
                ],
                why_resume_worthy="Proves hands-on competence with modern AI engineering, vector indexing, and grounded retrieval architectures.",
            ),
            ProjectIdea(
                title="Real-Time Campus Transport Demand Forecaster",
                problem_statement="College shuttle fleets experience severe overcrowding during peak lecture transitions due to static scheduling.",
                real_world_use_case="Campus fleet administration dynamically adjusts vehicle dispatch using hourly transit volume forecasting.",
                required_skills=["Time-Series Analysis", "Pandas", "Scikit-Learn", "FastAPI"],
                suggested_stack=["Python 3.11+", "Pandas", "Scikit-Learn", "FastAPI", "Plotly"],
                key_features=[
                    "Time-series lag feature creation from simulated tap-in sensor logs",
                    "Multi-step forward demand forecasting with seasonal trend adjustment",
                    "Peak overcrowding alert notification generator",
                    "Live REST endpoint serving 4-hour forward passenger count forecasts",
                ],
                milestones=[
                    "Engineer temporal features (hour of day, day of week, exam period flags)",
                    "Train baseline regression vs gradient boosted decision tree forecaster",
                    "Compute mean absolute percentage error (MAPE) and visualize residuals",
                    "Construct API endpoint returning structured forecast distributions",
                ],
                why_resume_worthy="Demonstrates real-world time-series processing, feature engineering, and operational systems thinking.",
            ),
        ]

    project_suggestions = ProjectSuggestions(projects=projects)

    return PlanResult(
        roles_analysis=roles_analysis,
        skill_gaps=skill_gaps,
        roadmap=roadmap,
        projects=project_suggestions,
    )
