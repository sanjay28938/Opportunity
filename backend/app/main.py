import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.profiles import router as profiles_router
from app.api.plans import router as plans_router
from app.api.admin_colleges import router as admin_colleges_router
from app.api.domains import router as domains_router
from app.api.diagnostic import router as diagnostic_router
from app.api.admin_test_sets import router as admin_test_sets_router
from app.api.checkpoints import router as checkpoints_router
from app.api.activities import router as activities_router
from app.api.portfolio import router as portfolio_router
from app.api.community import router as community_router
from app.api.notifications import router as notifications_router
from app.api.cohorts import router as cohorts_router
from app.api.curriculum import router as curriculum_router
from app.api.admin_syllabus import router as admin_syllabus_router
from app.api.admin_milestones import router as admin_milestones_router
from app.api.idea_board import router as idea_board_router
from app.api.college_ideas import router as college_ideas_router
from app.api.understanding import router as understanding_router
from app.config import settings
from app.database import Base, engine, SessionLocal
from app.services.plan_service import is_mock_mode_active
from app.services.scheduler_service import run_checkpoint_scheduler
import app.models  # ensure models are registered with Base metadata

logger = logging.getLogger("opportunity.api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    if is_mock_mode_active():
        logger.warning(
            "\n" + "=" * 70 + "\n"
            "⚠️  WARNING: AI_MOCK_MODE IS ENABLED!\n"
            "    Career plans will be generated using offline mock generator.\n"
            "    Calls to Google Gemini API are bypassed.\n"
            + "=" * 70
        )
    # Recover missed checkpoint openings at startup (idempotent)
    try:
        with SessionLocal() as db:
            run_checkpoint_scheduler(db)
    except Exception as e:
        logger.warning("Scheduler startup recovery encountered: %s", e)
    yield


app = FastAPI(
    title="OpportunityAI API",
    description="Career planning API for college students in India",
    version="1.0.0",
    lifespan=lifespan,
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Security Headers Middleware
@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    return response


# Register routers
app.include_router(auth_router)
app.include_router(profiles_router)
app.include_router(plans_router)
app.include_router(checkpoints_router)
app.include_router(activities_router)
app.include_router(portfolio_router)
app.include_router(community_router)
app.include_router(admin_colleges_router)
app.include_router(domains_router)
app.include_router(diagnostic_router)
app.include_router(admin_test_sets_router)
app.include_router(notifications_router)
app.include_router(cohorts_router)
app.include_router(curriculum_router)
app.include_router(admin_syllabus_router)
app.include_router(admin_milestones_router)
app.include_router(idea_board_router)
app.include_router(college_ideas_router)
app.include_router(understanding_router)



@app.get("/health", tags=["system"], summary="Health check endpoint")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
