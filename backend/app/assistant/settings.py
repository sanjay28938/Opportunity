"""Configuration for the local agent system.

Settings are intentionally isolated from the main application settings so that
enabling the assistant never changes audited platform behaviour. Values are read
from ``AGENT_*`` environment variables (and ``backend/.env``), with safe defaults.
"""

from __future__ import annotations

from pathlib import Path
from urllib.parse import urlsplit

from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent.parent
AGENT_ENV_FILE = BACKEND_DIR / ".env"

_LOOPBACK_HOSTS = frozenset({"127.0.0.1", "localhost", "::1", "0:0:0:0:0:0:0:1"})


class AssistantSettings(BaseSettings):
    """Runtime configuration for the local multi-agent assistant."""

    ENABLED: bool = True

    # Local model runtime. ``auto`` probes Ollama, then llama.cpp, then deterministic.
    MODEL_PROVIDER: str = "auto"
    MODEL_BASE_URL: str = "http://127.0.0.1:11434"
    MODEL_NAME: str = "qwen2.5:3b-instruct"
    EMBEDDING_MODEL: str = "nomic-embed-text"
    ALLOW_REMOTE_MODEL: bool = False
    REQUEST_TIMEOUT_S: float = 30.0
    MAX_OUTPUT_TOKENS: int = 768
    TEMPERATURE: float = 0.2

    # Safety limits
    RATE_LIMIT_PER_MIN: int = 20
    MAX_INPUT_CHARS: int = 4000
    MAX_STEPS: int = 5
    MAX_TOOL_CALLS: int = 6
    MAX_CONTEXT_CHARS: int = 12000
    APPROVAL_TTL_MINUTES: int = 15
    RETENTION_DAYS: int = 90

    # Isolated state database
    DB_PATH: str = ".runtime/agent_system.db"

    model_config = SettingsConfigDict(
        env_prefix="AGENT_",
        env_file=[str(AGENT_ENV_FILE)],
        env_file_encoding="utf-8",
        extra="ignore",
    )

    @property
    def resolved_db_path(self) -> Path:
        raw = (self.DB_PATH or "").strip()
        path = Path(raw)
        if not path.is_absolute():
            path = BACKEND_DIR / path
        return path.resolve()

    @property
    def model_base_url(self) -> str:
        return (self.MODEL_BASE_URL or "").strip().rstrip("/")

    def is_loopback_model_url(self) -> bool:
        """Return True when the configured model base URL resolves to loopback only."""
        url = self.model_base_url
        if not url:
            return False
        host = urlsplit(url).hostname
        return bool(host) and host.lower() in _LOOPBACK_HOSTS

    def validate_model_url(self) -> None:
        """Fail closed when a remote model URL is configured without explicit opt-in."""
        if self.ALLOW_REMOTE_MODEL:
            return
        if not self.is_loopback_model_url():
            raise ValueError(
                "AGENT_MODEL_BASE_URL must be a loopback address (127.0.0.1/localhost/::1). "
                "Set AGENT_ALLOW_REMOTE_MODEL=true only if you intentionally use a remote runtime."
            )


assistant_settings = AssistantSettings()
