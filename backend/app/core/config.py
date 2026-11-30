import secrets
import warnings
from typing import List

from pydantic import Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

_INSECURE_DEFAULT = "nirnay-dev-secret-change-me"


class Settings(BaseSettings):
    """
    Application Settings loaded from Environment Variables.
    Strictly zero hardcoded secrets — SECRET_KEY auto-generated per process
    when not explicitly set via environment.
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    ENVIRONMENT: str = Field(default="development", description="Runtime environment")
    LOG_LEVEL: str = Field(default="INFO", description="Logging verbosity")
    APP_HOST: str = Field(default="0.0.0.0", description="FastAPI host bind")
    APP_PORT: int = Field(default=8000, description="FastAPI port bind")
    ALLOWED_ORIGINS: str = Field(
        default="http://localhost:3000,http://127.0.0.1:3000",
        description="Comma-separated CORS allowed origins",
    )

    # Voice / ASR Integrations
    WISPR_API_KEY: str = Field(default="", description="Wispr Flow API Token")
    WISPR_API_ENDPOINT: str = Field(
        default="https://api.wisprflow.ai/v1",
        description="Wispr Flow endpoint",
    )

    # LLM & Reasoning Services
    GEMINI_API_KEY: str = Field(default="", description="Gemini API Token")
    LLM_MODEL: str = Field(
        default="gemini-3.8-flash",
        description="Official fast Gemini model identifier (e.g. gemini-3.8-flash or gemini-3.5-flash-lite)",
    )
    LLM_TIMEOUT_SECONDS: float = Field(default=4.0, description="Strict LLM request timeout in seconds")
    RATE_LIMIT_PER_MINUTE: int = Field(default=60, description="Simple per-IP rate limit per minute")
    MAX_INPUT_CHARS: int = Field(default=1500, description="Maximum allowed user text input characters")

    # Database
    DATABASE_URL: str = Field(
        default="sqlite+aiosqlite:///./nirnay.db",
        description="Async SQLAlchemy database connection string",
    )

    # Security — set SECRET_KEY via environment variable in production.
    # If unset, a cryptographically random 64-hex-char key is generated per process.
    SECRET_KEY: str = Field(
        default=_INSECURE_DEFAULT,
        description="HMAC encryption key for state hashes. Must be set via SECRET_KEY env var in production.",
    )
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440

    @model_validator(mode="after")
    def _ensure_secret_key(self) -> "Settings":
        if self.SECRET_KEY == _INSECURE_DEFAULT:
            self.SECRET_KEY = secrets.token_hex(32)
            if self.ENVIRONMENT != "development":
                warnings.warn(
                    "SECRET_KEY was not set via environment variable. "
                    "A random key has been generated for this process. "
                    "Set SECRET_KEY in your .env or deployment config for production.",
                    stacklevel=2,
                )
        return self

    @property
    def cors_origins(self) -> List[str]:
        return [origin.strip() for origin in self.ALLOWED_ORIGINS.split(",") if origin.strip()]


settings = Settings()
