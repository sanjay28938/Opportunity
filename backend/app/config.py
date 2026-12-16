import hmac
import json
import tempfile
from urllib.parse import urlsplit
from pathlib import Path
from pydantic import computed_field, field_validator, model_validator, ValidationInfo
from pydantic_settings import BaseSettings, SettingsConfigDict

BACKEND_DIR = Path(__file__).resolve().parent.parent
ENV_FILE = BACKEND_DIR / ".env"

PRODUCTION_ENVIRONMENTS = frozenset({"production", "prod", "staging"})
TEST_ENVIRONMENTS = frozenset({"test", "testing"})
_KNOWN_INSECURE_EXACT_SECRETS = frozenset(
    {
        "dev_secret_key_opportunity_ai_2026_super_secure",
        "dev_credential_signing_key_opportunity_ai_2026_separate",
        "your_development_secret_key_change_in_prod",
        "change_in_prod",
        "changeme",
        "secret",
        "default",
        "insecure",
        "password",
        "test_secret_key_opportunity_ai_2026_super_secure",
    }
)
_KNOWN_INSECURE_SUBSTRINGS = (
    "dev_secret_key_opportunity_ai",
    "dev_credential_signing_key",
    "your_development_secret_key",
    "change_in_prod",
)
_MIN_PROD_SECRET_LENGTH = 32
_MIN_PROD_DISTINCT_CHARS = 10


def is_production_environment(environment: str) -> bool:
    """Return True when ENVIRONMENT specifies a production or staging tier."""
    return str(environment or "").lower().strip() in PRODUCTION_ENVIRONMENTS


def _validate_production_secret(value: str, field_name: str) -> None:
    """Validate that a cryptographic secret meets production strength requirements without echoing its value."""
    normalized = (value or "").strip()
    if not normalized:
        raise ValueError(f"{field_name} must be configured.")

    lowered = normalized.lower()
    if lowered in _KNOWN_INSECURE_EXACT_SECRETS or any(
        fragment in lowered for fragment in _KNOWN_INSECURE_SUBSTRINGS
    ):
        raise ValueError(
            f"{field_name} cannot use a default, placeholder, or development fallback key."
        )

    if len(normalized) < _MIN_PROD_SECRET_LENGTH:
        raise ValueError(
            f"{field_name} must be at least {_MIN_PROD_SECRET_LENGTH} characters."
        )

    if len(set(normalized)) < _MIN_PROD_DISTINCT_CHARS:
        raise ValueError(
            f"{field_name} must contain sufficient entropy (at least {_MIN_PROD_DISTINCT_CHARS} distinct characters)."
        )


_PROTECTED_DB_FILENAMES = frozenset(
    {
        "opportunity.db",
        "opportunity.db.bak",
        "pilot_live.db",
        "qa_sec013.db",
    }
)


def _is_within_directory(candidate: Path, parent: Path) -> bool:
    try:
        candidate.resolve().relative_to(parent.resolve())
        return True
    except ValueError:
        return False


def resolve_and_validate_throttle_db_path(
    raw_path: str, *, resolved_db_url: str, environment: str
) -> str:
    """Validates and resolves the persistent login-throttle SQLite path safely away from protected DBs."""
    configured = (raw_path or "").strip()
    if not configured:
        target = (BACKEND_DIR / ".runtime" / "auth_throttle.db").resolve()
    else:
        lowered = configured.lower()
        if lowered == ":memory:" or lowered.startswith("file:") or "://" in lowered:
            raise ValueError(
                "AUTH_THROTTLE_DB_PATH must be a filesystem path (in-memory or URI paths are not permitted)."
            )
        p = Path(configured).expanduser()
        if not p.is_absolute():
            p = BACKEND_DIR / p
        target = p.resolve()

    if target.name.lower() in _PROTECTED_DB_FILENAMES:
        raise ValueError(
            "AUTH_THROTTLE_DB_PATH cannot target or share protected application database files."
        )

    if resolved_db_url.startswith("sqlite:///"):
        main_db_raw = resolved_db_url[len("sqlite:///") :]
        if main_db_raw and main_db_raw != ":memory:":
            main_db_path = Path(main_db_raw).resolve()
            if target == main_db_path:
                raise ValueError("AUTH_THROTTLE_DB_PATH cannot equal DATABASE_URL.")

    if is_production_environment(environment):
        temp_roots = [Path(tempfile.gettempdir()).resolve(), Path("/tmp"), Path("/var/tmp")]
        for temp_dir in temp_roots:
            if _is_within_directory(target, temp_dir):
                raise ValueError(
                    "AUTH_THROTTLE_DB_PATH cannot reside inside temporary directories in production/staging."
                )

    return str(target)


class Settings(BaseSettings):
    ENVIRONMENT: str = "development"
    DATABASE_URL: str = "sqlite:///./opportunity.db"
    SECRET_KEY: str = ""
    CREDENTIAL_SIGNING_KEY: str = ""
    CREDENTIAL_SIGNING_KEY_ID: str = "k2026_cred_v2"
    CREDENTIAL_SIGNING_LEGACY_KEY: str = ""
    CREDENTIAL_SIGNING_KEYS: str = ""
    ALGORITHM: str = "HS256"
    # SECURITY (Batch F, D5): short-lived access tokens (15 min) with opaque
    # rotating refresh tokens. NOTE: live .env currently overrides
    # ACCESS_TOKEN_EXPIRE_MINUTES=1440; the deployment window must set it to
    # 15 (documented in the Batch F report) for the TTL half of D5 to bite.
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    PASSWORD_RESET_TOKEN_EXPIRE_MINUTES: int = 30
    # Dev/test convenience ONLY: echo the raw reset token in the API response
    # so local flows/tests can complete without an email provider. Never
    # enable outside local development; production delivery uses SMTP or
    # admin-mediated recovery (tokens are always stored hashed/single-use).
    PASSWORD_RESET_EXPOSE_TOKEN_IN_DEV: bool = False
    EMAIL_TRANSPORT: str = "mock"  # mock | smtp | disabled
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USERNAME: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM_EMAIL: str = ""
    SMTP_USE_TLS: bool = True
    SMTP_USE_SSL: bool = False
    SMTP_TIMEOUT_SECONDS: float = 10.0
    APP_PUBLIC_URL: str = "http://localhost:3000"
    ALLOWED_ORIGINS: str = "http://localhost:3000,http://127.0.0.1:3000"

    # AI Provider Settings
    GEMINI_API_KEY: str = ""
    GEMINI_MODEL: str = "gemini-2.5-flash"
    GEMINI_FALLBACK_MODEL: str = "gemini-2.5-flash"
    GEMINI_TIMEOUT_SECONDS: float = 25.0

    # Development Mock Mode
    AI_MOCK_MODE: bool = False

    # Local Multi-Agent AI Runtime (100% Free Open-Source Loopback Only)
    LOCAL_AI_ENABLED: bool = True
    LOCAL_AI_PROVIDER: str = "ollama"
    LOCAL_AI_BASE_URL: str = "http://127.0.0.1:11434"
    LOCAL_AI_MODEL: str = "qwen2.5:3b-instruct"
    LOCAL_AI_FALLBACK_MODEL: str = "qwen2.5:3b-instruct"
    LOCAL_EMBEDDING_MODEL: str = "nomic-embed-text:latest"
    LOCAL_AI_TIMEOUT_SECONDS: float = 45.0
    LOCAL_AI_NUM_CTX: int = 4096
    AGENT_MAX_STEPS: int = 6
    AGENT_RATE_LIMIT_PER_MINUTE: int = 20

    # Rate Limiting
    MAX_PLANS_PER_USER_PER_DAY: int = 5
    MAX_HINTS_PER_USER_PER_DAY: int = 20

    # Diagnostic Question Bank
    ALLOW_DRAFT_QUESTIONS: bool = False

    # Curriculum Learning Engine
    ALLOW_DRAFT_CONTENT: bool = False

    # Optional dedicated HMAC key for short-lived recall challenge tokens
    CHALLENGE_SIGNING_KEY: str = ""

    # Code Execution Sandbox Policy
    ALLOW_UNSAFE_HOST_EXECUTION: bool = False

    # Reverse-proxy and persistent login throttle configuration (SEC-014 / SEC-014A)
    TRUST_PROXY_HEADERS: bool = False
    TRUSTED_PROXY_IPS: str = "127.0.0.1,::1"
    AUTH_THROTTLE_DB_PATH: str = ""

    @field_validator("ALLOW_UNSAFE_HOST_EXECUTION", mode="after")
    @classmethod
    def enforce_safe_host_execution_in_prod(cls, v: bool, info: ValidationInfo) -> bool:
        env = str(info.data.get("ENVIRONMENT", "development")).lower().strip()
        if env in ("production", "prod", "staging"):
            return False
        return v

    @field_validator("LOCAL_AI_BASE_URL", mode="after")
    @classmethod
    def validate_local_ai_loopback(cls, v: str) -> str:
        raw = (v or "").strip().rstrip("/")
        if not raw:
            return "http://127.0.0.1:11434"
        parsed = urlsplit(raw)
        host = (parsed.hostname or "").lower()
        if parsed.scheme not in ("http", "https") or host not in ("127.0.0.1", "localhost", "::1"):
            raise ValueError(
                "LOCAL_AI_BASE_URL must target loopback (127.0.0.1, localhost, or ::1) to guarantee local-only inference."
            )
        return raw

    @staticmethod
    def _parse_credential_signing_keys(raw: str) -> dict[str, str]:
        """Parse optional JSON keyring mapping retired key_ids to non-empty signing secrets."""
        configured = (raw or "").strip()
        if not configured:
            return {}
        try:
            loaded = json.loads(configured)
        except json.JSONDecodeError as exc:
            raise ValueError("CREDENTIAL_SIGNING_KEYS must be a valid JSON object mapping key IDs to secrets.") from exc
        if not isinstance(loaded, dict):
            raise ValueError("CREDENTIAL_SIGNING_KEYS must be a JSON object mapping key IDs to secrets.")

        parsed: dict[str, str] = {}
        for raw_kid, raw_secret in loaded.items():
            if not isinstance(raw_kid, str) or not isinstance(raw_secret, str):
                raise ValueError("CREDENTIAL_SIGNING_KEYS entries must map string key IDs to string secrets.")
            kid = raw_kid.strip()
            secret = raw_secret.strip()
            if not kid or len(kid) > 32:
                raise ValueError("CREDENTIAL_SIGNING_KEYS key IDs must be between 1 and 32 characters.")
            if not secret:
                raise ValueError(f"CREDENTIAL_SIGNING_KEYS[{kid}] cannot be empty.")
            if kid in parsed:
                raise ValueError(f"CREDENTIAL_SIGNING_KEYS contains duplicate key ID '{kid}'.")
            parsed[kid] = secret
        return parsed

    @model_validator(mode="after")
    def validate_production_secrets(self) -> "Settings":
        """Fail fast on missing, default, weak, or shared cryptographic keys in production/staging."""
        parsed_keyring = self._parse_credential_signing_keys(self.CREDENTIAL_SIGNING_KEYS)
        active_kid = (self.CREDENTIAL_SIGNING_KEY_ID or "").strip()
        if not active_kid or len(active_kid) > 32:
            raise ValueError("CREDENTIAL_SIGNING_KEY_ID must be between 1 and 32 characters.")

        if active_kid in parsed_keyring and not hmac.compare_digest(
            parsed_keyring[active_kid].encode("utf-8"),
            self.CREDENTIAL_SIGNING_KEY.strip().encode("utf-8"),
        ):
            raise ValueError(
                f"CREDENTIAL_SIGNING_KEYS[{active_kid}] conflicts with active CREDENTIAL_SIGNING_KEY."
            )

        # Fail fast in every non-test environment (development included): signing keys must be
        # explicitly configured, strong, non-default, and mutually distinct. Test environments
        # are exempt so ephemeral in-memory suites can run without real secrets.
        _env_lower = str(self.ENVIRONMENT or "").lower().strip()
        if _env_lower not in TEST_ENVIRONMENTS and not is_production_environment(self.ENVIRONMENT):
            _errors: list[str] = []
            for _value, _field_name in (
                (self.SECRET_KEY, "SECRET_KEY"),
                (self.CREDENTIAL_SIGNING_KEY, "CREDENTIAL_SIGNING_KEY"),
            ):
                try:
                    _validate_production_secret(_value, _field_name)
                except ValueError as exc:
                    _errors.append(str(exc))
            if self.SECRET_KEY.strip() and self.CREDENTIAL_SIGNING_KEY.strip() and hmac.compare_digest(
                self.SECRET_KEY.strip().encode("utf-8"),
                self.CREDENTIAL_SIGNING_KEY.strip().encode("utf-8"),
            ):
                _errors.append(
                    "CREDENTIAL_SIGNING_KEY must be distinct and configured independently from SECRET_KEY."
                )
            if _errors:
                raise ValueError("; ".join(_errors))

        if is_production_environment(self.ENVIRONMENT):
            errors: list[str] = []
            for value, field_name in (
                (self.SECRET_KEY, "SECRET_KEY"),
                (self.CREDENTIAL_SIGNING_KEY, "CREDENTIAL_SIGNING_KEY"),
            ):
                try:
                    _validate_production_secret(value, field_name)
                except ValueError as exc:
                    errors.append(str(exc))

            if self.SECRET_KEY.strip() and self.CREDENTIAL_SIGNING_KEY.strip() and hmac.compare_digest(
                self.SECRET_KEY.strip().encode("utf-8"),
                self.CREDENTIAL_SIGNING_KEY.strip().encode("utf-8"),
            ):
                errors.append(
                    "CREDENTIAL_SIGNING_KEY must be distinct and configured independently from SECRET_KEY in production/staging."
                )

            if self.CREDENTIAL_SIGNING_LEGACY_KEY.strip():
                try:
                    _validate_production_secret(self.CREDENTIAL_SIGNING_LEGACY_KEY, "CREDENTIAL_SIGNING_LEGACY_KEY")
                except ValueError as exc:
                    errors.append(str(exc))
                if hmac.compare_digest(
                    self.SECRET_KEY.strip().encode("utf-8"),
                    self.CREDENTIAL_SIGNING_LEGACY_KEY.strip().encode("utf-8"),
                ):
                    errors.append(
                        "CREDENTIAL_SIGNING_LEGACY_KEY must be distinct from SECRET_KEY in production/staging."
                    )

            for kid, key_secret in parsed_keyring.items():
                try:
                    _validate_production_secret(key_secret, f"CREDENTIAL_SIGNING_KEYS[{kid}]")
                except ValueError as exc:
                    errors.append(str(exc))
                if hmac.compare_digest(
                    self.SECRET_KEY.strip().encode("utf-8"),
                    key_secret.encode("utf-8"),
                ):
                    errors.append(
                        f"CREDENTIAL_SIGNING_KEYS[{kid}] must be distinct from SECRET_KEY in production/staging."
                    )

            if self.CHALLENGE_SIGNING_KEY.strip():
                try:
                    _validate_production_secret(self.CHALLENGE_SIGNING_KEY, "CHALLENGE_SIGNING_KEY")
                except ValueError as exc:
                    errors.append(str(exc))
                if hmac.compare_digest(
                    self.SECRET_KEY.strip().encode("utf-8"),
                    self.CHALLENGE_SIGNING_KEY.strip().encode("utf-8"),
                ):
                    errors.append(
                        "CHALLENGE_SIGNING_KEY must be distinct from SECRET_KEY in production/staging."
                    )

            if errors:
                raise ValueError("; ".join(errors))
        return self

    def get_credential_signing_key(self) -> bytes:
        """Return the dedicated key bytes used exclusively for project credential HMAC signatures."""
        return self.CREDENTIAL_SIGNING_KEY.encode("utf-8")

    def get_credential_legacy_signing_key(self) -> bytes | None:
        """Return optional explicit legacy verification key bytes (never reuses JWT SECRET_KEY)."""
        legacy = (self.CREDENTIAL_SIGNING_LEGACY_KEY or "").strip()
        if not legacy:
            return None
        if hmac.compare_digest(
            legacy.encode("utf-8"),
            self.SECRET_KEY.strip().encode("utf-8"),
        ):
            return None
        return legacy.encode("utf-8")

    def get_credential_verification_keys(self) -> dict[str, bytes]:
        """Return verification keyring indexed by explicit key_id without falling back to JWT SECRET_KEY."""
        active_kid = (self.CREDENTIAL_SIGNING_KEY_ID or "").strip()
        ring: dict[str, bytes] = {}
        if active_kid:
            ring[active_kid] = self.get_credential_signing_key()

        jwt_bytes = self.SECRET_KEY.strip().encode("utf-8")
        for kid, secret in self._parse_credential_signing_keys(self.CREDENTIAL_SIGNING_KEYS).items():
            if kid == active_kid:
                continue
            secret_bytes = secret.encode("utf-8")
            if jwt_bytes and hmac.compare_digest(secret_bytes, jwt_bytes):
                continue
            ring[kid] = secret_bytes

        legacy_bytes = self.get_credential_legacy_signing_key()
        if legacy_bytes is not None:
            for legacy_kid in ("k2026_primary", "k1"):
                if legacy_kid not in ring:
                    ring[legacy_kid] = legacy_bytes
        return ring

    def get_challenge_signing_key(self) -> bytes:
        """Return domain-separated HMAC key bytes for recall challenge tokens (never raw JWT SECRET_KEY)."""
        explicit = (self.CHALLENGE_SIGNING_KEY or "").strip()
        if explicit:
            return explicit.encode("utf-8")
        return hmac.new(
            self.CREDENTIAL_SIGNING_KEY.encode("utf-8"),
            b"opportunity_ai:spaced_review_challenge:v1",
            "sha256",
        ).digest()

    @model_validator(mode="after")
    def validate_throttle_db_config(self) -> "Settings":
        resolve_and_validate_throttle_db_path(
            self.AUTH_THROTTLE_DB_PATH,
            resolved_db_url=self.resolved_database_url,
            environment=self.ENVIRONMENT,
        )
        return self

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
    def resolved_auth_throttle_db_path(self) -> str:
        return resolve_and_validate_throttle_db_path(
            self.AUTH_THROTTLE_DB_PATH,
            resolved_db_url=self.resolved_database_url,
            environment=self.ENVIRONMENT,
        )

    @computed_field
    @property
    def cors_origins(self) -> list[str]:
        """Returns allowed CORS origins, strictly excluding wildcards and dev localhost origins in production/staging."""
        raw_configured = [
            origin.strip().rstrip("/")
            for origin in self.ALLOWED_ORIGINS.split(",")
            if origin.strip() and "*" not in origin
        ]

        if is_production_environment(self.ENVIRONMENT):
            prod_origins: list[str] = []
            for origin in raw_configured:
                parsed = urlsplit(origin)
                host = (parsed.hostname or "").lower()
                if parsed.scheme not in ("http", "https") or not host:
                    continue
                # Exclude loopback/dev origins from production CORS trust lists
                if host in ("localhost", "127.0.0.1", "::1"):
                    continue
                if origin not in prod_origins:
                    prod_origins.append(origin)
            return prod_origins

        # Non-production: trust exactly the configured origins (no implicit sibling-port
        # trust). Devs who need another local origin must list it in ALLOWED_ORIGINS.
        return raw_configured or ["http://localhost:3000"]



settings = Settings()
