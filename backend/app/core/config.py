"""Centralized runtime settings with explicit operational semantics."""

from __future__ import annotations

from pathlib import Path

from pydantic import Field, PostgresDsn, computed_field, model_validator
from pydantic_core import MultiHostUrl
from pydantic_settings import BaseSettings, SettingsConfigDict

from app.core.operational import Environment


ROOT_ENV_FILE = Path(__file__).resolve().parents[3] / ".env"
PLACEHOLDER_VALUES = {
    "",
    "changethis",
    "CHANGE-THIS-IN-PRODUCTION-USE-openssl-rand-hex-32",
}


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=ROOT_ENV_FILE,
        env_ignore_empty=True,
        extra="ignore",
    )

    PROJECT_NAME: str = "SynapWork AI"
    API_V1_STR: str = "/api/v1"

    ENVIRONMENT: Environment = Environment.LOCAL
    DEMO_MODE: bool = True
    ALLOW_DEGRADED_AI: bool = True

    SECRET_KEY: str = "CHANGE-THIS-IN-PRODUCTION-USE-openssl-rand-hex-32"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 8

    POSTGRES_SERVER: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "postgres"
    POSTGRES_PASSWORD: str = "postgres"
    POSTGRES_DB: str = "synapwork"

    GROQ_API_KEY: str = ""
    GROQ_MODEL: str = Field(
        default="llama-3.1-8b-instant",
        validation_alias="AI_MODEL_GROQ",
    )

    ANALYTICS_MIN_COHORT_SIZE: int = 5

    FIRST_SUPERUSER: str = "admin@synapwork.demo"
    FIRST_SUPERUSER_PASSWORD: str = "demo1234"

    BACKEND_CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:80"]

    @computed_field
    @property
    def SQLALCHEMY_DATABASE_URI(self) -> PostgresDsn:
        return MultiHostUrl.build(
            scheme="postgresql+psycopg",
            username=self.POSTGRES_USER,
            password=self.POSTGRES_PASSWORD,
            host=self.POSTGRES_SERVER,
            port=self.POSTGRES_PORT,
            path=self.POSTGRES_DB,
        )

    @computed_field
    @property
    def all_cors_origins(self) -> list[str]:
        return self.BACKEND_CORS_ORIGINS

    @computed_field
    @property
    def effective_ai_mode(self) -> str:
        if self.GROQ_API_KEY and self.GROQ_API_KEY not in PLACEHOLDER_VALUES:
            return "groq"
        return "fallback" if self.ALLOW_DEGRADED_AI else "disabled"

    @model_validator(mode="after")
    def validate_operational_contract(self) -> "Settings":
        if self.ENVIRONMENT != Environment.LOCAL:
            if self.SECRET_KEY in PLACEHOLDER_VALUES:
                raise ValueError("SECRET_KEY must be set for non-local environments.")
            if self.POSTGRES_PASSWORD in PLACEHOLDER_VALUES:
                raise ValueError("POSTGRES_PASSWORD must be set for non-local environments.")
            if self.FIRST_SUPERUSER_PASSWORD in PLACEHOLDER_VALUES:
                raise ValueError(
                    "FIRST_SUPERUSER_PASSWORD must be set for non-local environments."
                )
        if not self.ALLOW_DEGRADED_AI and self.effective_ai_mode != "groq":
            raise ValueError(
                "ALLOW_DEGRADED_AI is false, but GROQ_API_KEY is not configured."
            )
        return self


settings = Settings()
