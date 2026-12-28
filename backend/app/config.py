"""Validated application configuration; secrets are environment-only."""

import re
from functools import lru_cache
from pathlib import Path
from typing import Literal
from urllib.parse import urlparse

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

ROOT_DIR = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT_DIR / ".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )
    app_env: Literal["development", "test", "staging", "production"] = "development"
    app_name: str = "Ask for the Title"
    log_level: str = "INFO"
    public_base_url: str = "http://localhost:8000"
    render_external_url: str | None = None
    allowed_frontend_origin: str = "http://localhost:5173"
    database_url: str = "postgresql+asyncpg://asktitle:local-development-only@localhost:5432/asktitle"
    redis_url: str = "redis://localhost:6379/0"
    redis_session_ttl_seconds: int = Field(default=3600, ge=60, le=86400)
    db_pool_size: int = Field(default=5, ge=1, le=20)
    db_max_overflow: int = Field(default=2, ge=0, le=20)
    call_retention_days: int = Field(default=90, ge=1, le=3650)
    retention_interval_hours: int = Field(default=24, ge=1, le=168)
    twilio_account_sid: str | None = None
    twilio_auth_token: SecretStr | None = None
    twilio_phone_number: str | None = None
    google_api_key: SecretStr | None = None
    gemini_model: str = "gemini-3.8-flash"
    gemini_timeout_seconds: float = Field(default=1.2, ge=0.2, le=5.0)
    jwt_secret: SecretStr = SecretStr("development-only-change-this-secret-before-deploy")
    jwt_algorithm: str = "HS256"
    jwt_access_token_minutes: int = Field(default=60, ge=5, le=1440)
    admin_email: str | None = None
    admin_password_hash: str | None = None
    rate_limit_per_minute: int = Field(default=60, ge=1, le=600)

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def twilio_configured(self) -> bool:
        return bool(self.twilio_account_sid and self.twilio_auth_token and self.twilio_phone_number)

    @property
    def gemini_configured(self) -> bool:
        return bool(self.google_api_key and self.google_api_key.get_secret_value())

    @field_validator("database_url", mode="before")
    @classmethod
    def normalise_async_database_url(cls, value: str) -> str:
        """Accept managed PostgreSQL URLs and enforce the asyncpg SQLAlchemy driver."""
        if value.startswith("postgres://"):
            return "postgresql+asyncpg://" + value.removeprefix("postgres://")
        if value.startswith("postgresql://"):
            return "postgresql+asyncpg://" + value.removeprefix("postgresql://")
        return value

    @field_validator("public_base_url")
    @classmethod
    def validate_public_base_url(cls, value: str) -> str:
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("PUBLIC_BASE_URL must be an absolute HTTP(S) URL")
        return value.rstrip("/")

    @field_validator("allowed_frontend_origin")
    @classmethod
    def validate_frontend_origin(cls, value: str) -> str:
        parsed = urlparse(value)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc:
            raise ValueError("ALLOWED_FRONTEND_ORIGIN must be an absolute HTTP(S) origin")
        return value.rstrip("/")

    @field_validator("twilio_phone_number")
    @classmethod
    def validate_twilio_phone_number(cls, value: str | None) -> str | None:
        if value is not None and not re.fullmatch(r"\+[1-9]\d{7,14}", value):
            raise ValueError("TWILIO_PHONE_NUMBER must be a valid E.164 number")
        return value

    @model_validator(mode="after")
    def validate_production_secrets(self):
        if self.render_external_url:
            parsed_external_url = urlparse(self.render_external_url)
            if parsed_external_url.scheme != "https" or not parsed_external_url.netloc:
                raise ValueError("RENDER_EXTERNAL_URL must be an absolute HTTPS URL")
            render_origin = self.render_external_url.rstrip("/")
            if self.public_base_url == "http://localhost:8000":
                self.public_base_url = render_origin
            if self.allowed_frontend_origin == "http://localhost:5173":
                self.allowed_frontend_origin = render_origin

        if self.is_production:
            if not self.public_base_url.startswith("https://"):
                raise ValueError("Production PUBLIC_BASE_URL must use HTTPS")
            secret = self.jwt_secret.get_secret_value()
            placeholder_prefixes = ("development-only", "replace-with", "change-me", "changeme", "example")
            if len(secret) < 32 or secret.casefold().startswith(placeholder_prefixes):
                raise ValueError("JWT_SECRET must be a unique, non-placeholder value of at least 32 characters")
            if "local-development-only" in self.database_url:
                raise ValueError("Production DATABASE_URL must not use the development password")
            if not self.twilio_configured or not self.gemini_configured:
                raise ValueError("Twilio credentials and GOOGLE_API_KEY are required in production")
            if not self.admin_email or not self.admin_password_hash:
                raise ValueError("ADMIN_EMAIL and ADMIN_PASSWORD_HASH are required in production")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
