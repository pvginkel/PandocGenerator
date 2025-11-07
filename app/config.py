"""Configuration management using Pydantic settings."""

import os
from functools import lru_cache
from pathlib import Path

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_ENV_FILES: tuple[Path, ...] = (BASE_DIR / ".env",)
ENV_FILE_OVERRIDES: dict[str, tuple[Path, ...]] = {
    "testing": (BASE_DIR / ".env.test",),
}


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # Flask settings
    SECRET_KEY: str = Field(default="dev-secret-key-change-in-production")
    FLASK_ENV: str = Field(default="development")
    DEBUG: bool = Field(default=True)

    # File system directories
    OUTPUT_DIR: str = Field(
        default="/tmp/pandoc-converter/output",
        description="Directory for generated documents"
    )
    TRASH_DIR: str = Field(
        default="/tmp/pandoc-converter/trash",
        description="Directory for soft-deleted documents"
    )
    TEMP_DIR: str = Field(
        default="/tmp/pandoc-converter/temp",
        description="Directory for temporary files during conversion"
    )

    # Upload and file size limits
    MAX_UPLOAD_SIZE: int = Field(
        default=100 * 1024 * 1024,  # 100MB
        description="Maximum upload file size in bytes"
    )

    # CORS settings
    CORS_ORIGINS: list[str] = Field(
        default=["http://localhost:3000"],
        description="Allowed CORS origins"
    )

    # External tool paths (None = use system PATH)
    PANDOC_PATH: str | None = Field(
        default=None,
        description="Optional explicit path to pandoc binary"
    )
    XELATEX_PATH: str | None = Field(
        default=None,
        description="Optional explicit path to xelatex binary"
    )

    # Graceful shutdown settings
    GRACEFUL_SHUTDOWN_TIMEOUT: int = Field(
        default=600,
        description="Maximum seconds to wait for tasks during shutdown (10 minutes)"
    )

    # Temporary file cleanup settings
    TEMP_FILE_CLEANUP_AGE_HOURS: float = Field(
        default=24.0,
        description="Hours after which temporary files are cleaned up"
    )

    @property
    def is_testing(self) -> bool:
        """Check if running in testing environment."""
        return self.FLASK_ENV == "testing"


@lru_cache
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings(_env_file=_resolve_env_files())  # type: ignore[call-arg]


def _resolve_env_files() -> tuple[str, ...]:
    """Select environment files based on FLASK_ENV."""
    env = os.getenv("FLASK_ENV")
    candidate_paths: list[Path] = list(DEFAULT_ENV_FILES)

    override = ENV_FILE_OVERRIDES.get(env or "")
    if override:
        candidate_paths.extend(override)

    unique_paths = dict.fromkeys(candidate_paths)
    return tuple(str(path) for path in unique_paths)
