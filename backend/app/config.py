from pathlib import Path
from pydantic import computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BACKEND_DIR / ".env"


class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "sqlite:///./opportunity.db"
    SECRET_KEY: str = "dev_secret_key_opportunity_ai_2026_super_secure"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000,http://localhost:3001,http://127.0.0.1:3001,http://localhost:3002,http://127.0.0.1:3002"

    # AI Provider Settings
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_FALLBACK_MODEL: str = "gemini-2.5-flash"
    GEMINI_TIMEOUT_SECONDS: float = 25.0

    # Development Mock Mode
    AI_MOCK_MODE: bool = False

    # Rate Limiting
    MAX_PLANS_PER_USER_PER_DAY: int = 5
    MAX_HINTS_PER_USER_PER_DAY: int = 20

    # Diagnostic Question Bank
    ALLOW_DRAFT_QUESTIONS: bool = False

    # Curriculum Learning Engine
    ALLOW_DRAFT_CONTENT: bool = False

    model_config = SettingsConfigDict(
        env_file=[str(ENV_FILE), ".env"],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @computed_field
    @property
    def resolved_database_url(self) -> str:
        url = self.DATABASE_URL
        if url.startswith("sqlite:///./"):
            rel = url[len("sqlite:///./") :]
            return f"sqlite:///{(BACKEND_DIR / rel).resolve().as_posix()}"
        if url == "sqlite:///opportunity.db":
            return f"sqlite:///{(BACKEND_DIR / 'opportunity.db').resolve().as_posix()}"
        return url

    @computed_field
    @property
    def cors_origins(self) -> list[str]:
        # Disallow wildcard '*' to prevent credential leakage
        configured = [
            origin.strip()
            for origin in self.ALLOWED_ORIGINS.split(",")
            if origin.strip() and origin.strip() != "*"
        ]
        # Always allow standard local dev origins (3000, 3001, 3002) for smooth DX
        local_dev_defaults = [
            "http://localhost:3000",
            "http://127.0.0.1:3000",
            "http://localhost:3001",
            "http://127.0.0.1:3001",
            "http://localhost:3002",
            "http://127.0.0.1:3002",
        ]
        for dev_origin in local_dev_defaults:
            if dev_origin not in configured:
                configured.append(dev_origin)
        return configured or ["http://localhost:3000"]



settings = Settings()
