import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.auth import router as auth_router
from app.api.profiles import router as profiles_router
from app.api.plans import router as plans_router
from app.config import settings
from app.database import Base, engine
import app.models  # ensure models are registered with Base metadata

logger = logging.getLogger("opportunity.api")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Ensure tables exist (helpful for local dev; Alembic manages migrations)
    Base.metadata.create_all(bind=engine)
    if settings.AI_MOCK_MODE:
        logger.warning(
            "\n" + "=" * 70 + "\n"
            "⚠️  WARNING: AI_MOCK_MODE IS ENABLED!\n"
            "    Career plans will be generated using offline mock generator.\n"
            "    Calls to Google Gemini API are bypassed.\n"
            + "=" * 70
        )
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

# Register routers
app.include_router(auth_router)
app.include_router(profiles_router)
app.include_router(plans_router)


@app.get("/health", tags=["system"], summary="Health check endpoint")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
