import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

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
from app.api.admin_pilot import router as admin_pilot_router
from app.api.admin_milestones import router as admin_milestones_router
from app.api.idea_board import router as idea_board_router
from app.api.college_ideas import router as college_ideas_router
from app.api.understanding import router as understanding_router
from app.api.projects import router as projects_router
from app.api.adaptive import router as adaptive_router
from app.api.badges import router as badges_router
from app.api.college_intelligence import router as college_intelligence_router
from app.api.talent import router as talent_router
from app.api.subscriptions import router as subscriptions_router
from app.api.recruitment import router as recruitment_router
from app.api.agents import router as agents_router
from app.api.admission import router as admission_router
from app.api.rankings import router as rankings_router
from app.assistant.api import router as assistant_router, warmup as assistant_warmup
from app.assistant.settings import assistant_settings
from app.config import is_production_environment, settings
from app.database import Base, engine, SessionLocal
from app.services.plan_service import is_mock_mode_active
from app.services.project_storage_service import SecurityViolationException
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
    if assistant_settings.ENABLED:
        # Isolated local assistant warm-up; failures never block application startup.
        assistant_warmup()
    yield


# SECURITY REMEDIATION (M-SEC-04): interactive docs/OpenAPI are disabled in
# production/staging so the full route/schema map is not unauthenticated-public there.
_IS_PROD = is_production_environment(settings.ENVIRONMENT)
app = FastAPI(
    title="OpportunityAI API",
    description="Career planning API for college students in India",
    version="1.0.0",
    lifespan=lifespan,
    docs_url=None if _IS_PROD else "/docs",
    redoc_url=None if _IS_PROD else "/redoc",
    openapi_url=None if _IS_PROD else "/openapi.json",
)

CORS_ALLOWED_METHODS = ["GET", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"]
CORS_ALLOWED_HEADERS = ["Authorization", "Content-Type", "Accept"]
STRICT_API_CSP = "default-src 'none'; frame-ancestors 'none'; base-uri 'none'; form-action 'none'"
DEV_DOCS_CSP = (
    "default-src 'self'; script-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; "
    "style-src 'self' 'unsafe-inline' https://cdn.jsdelivr.net; img-src 'self' data: https:; "
    "frame-ancestors 'none'; base-uri 'self'"
)
PERMISSIONS_POLICY = "camera=(), microphone=(), geolocation=(), payment=(), usb=(), interest-cohort=()"


def _is_loopback_request(request: Request) -> bool:
    host = (request.url.hostname or request.headers.get("host", "").split(":")[0] or "").lower()
    return host in ("localhost", "127.0.0.1", "::1")


def _is_https_request(request: Request) -> bool:
    if (request.url.scheme or "").lower() == "https":
        return True
    forwarded_proto = request.headers.get("x-forwarded-proto", "").split(",")[0].strip().lower()
    return forwarded_proto == "https"


def apply_security_headers(response, request: Request) -> None:
    """Applies baseline HTTP security headers, API CSP, Permissions-Policy, and prod HSTS."""
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
    response.headers["Permissions-Policy"] = PERMISSIONS_POLICY

    in_prod = is_production_environment(settings.ENVIRONMENT)
    if not in_prod and request.url.path in ("/docs", "/redoc"):
        response.headers["Content-Security-Policy"] = DEV_DOCS_CSP
    else:
        response.headers["Content-Security-Policy"] = STRICT_API_CSP

    # Emit HSTS only in production/staging when HTTPS is active or assumed behind ingress TLS on non-loopback hosts
    if in_prod and (_is_https_request(request) or not _is_loopback_request(request)):
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"


# Configure CORS (never allow wildcard origins alongside credentials; disallow arbitrary methods/headers)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=CORS_ALLOWED_METHODS,
    allow_headers=CORS_ALLOWED_HEADERS,
)


@app.exception_handler(SecurityViolationException)
async def security_violation_exception_handler(
    request: Request, exc: SecurityViolationException
):
    logger.warning(
        "SecurityViolationException handled globally on %s %s: %s",
        request.method,
        request.url.path,
        str(exc)[:200],
    )
    response = JSONResponse(
        status_code=status.HTTP_403_FORBIDDEN,
        content={"detail": "Operation rejected by workspace security policy."},
    )
    apply_security_headers(response, request)
    return response


# Security Headers Middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    apply_security_headers(response, request)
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
app.include_router(admin_pilot_router)
# SECURITY REMEDIATION (M-SEC-20): deprecated /api alias mounts removed after
# frontend cutover grep showed zero /api/admin/pilot or /api/recruitment callers
# (see test_security_batch11_sec015_stage1). Rollback = re-add the two alias
# include_router lines with prefix="/api".
app.include_router(admin_milestones_router)
app.include_router(idea_board_router)
app.include_router(college_ideas_router)
app.include_router(understanding_router)
app.include_router(projects_router)
app.include_router(adaptive_router)
app.include_router(badges_router)
app.include_router(college_intelligence_router)
app.include_router(talent_router)
app.include_router(subscriptions_router)
app.include_router(recruitment_router)
# Local multi-agent assistant (additive; isolated state DB; no main-schema migration)
app.include_router(assistant_router)
app.include_router(agents_router)
app.include_router(admission_router)
app.include_router(rankings_router)


@app.get("/health", tags=["system"], summary="Health check endpoint")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
