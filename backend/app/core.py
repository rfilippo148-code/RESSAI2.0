from functools import lru_cache
from typing import Literal
from pydantic import Field, SecretStr, field_validator, model_validator
from urllib.parse import urlsplit
from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    app_env: Literal["development", "test", "staging", "production"] = "development"
    app_debug: bool = False
    app_secret_key: SecretStr = SecretStr("")
    database_url: str = "postgresql+asyncpg://ressai:local_only_change_me@localhost:5432/ressai"
    redis_url: str = "redis://:local_only_change_me@localhost:6379/0"
    litellm_base_url: str = "http://litellm:4000"
    litellm_api_key: SecretStr = SecretStr("")
    ai_model_routes_json: str = "[]"
    alertmanager_webhook_secret_file: str = "/run/secrets/alertmanager_webhook_token"
    cors_origins: list[str] = Field(default_factory=lambda: ["http://localhost:3000"])
    ai_monthly_budget_eur: float = Field(default=30, ge=0)
    infra_monthly_budget_eur: float = Field(default=20, ge=0)
    commercial_initial_capital_eur: float = Field(default=500, ge=0)
    simulation_days: int = Field(default=14, ge=14)
    bootstrap_owner_email: str | None = None
    bootstrap_owner_password: SecretStr | None = None
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    @field_validator("app_secret_key")
    @classmethod
    def production_secret(cls, value: SecretStr, info):
        if info.data.get("app_env") == "production" and len(value.get_secret_value()) < 32:
            raise ValueError("APP_SECRET_KEY deve avere almeno 32 caratteri in produzione.")
        return value

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_origins(cls, value):
        return [x.strip() for x in value.split(",") if x.strip()] if isinstance(value, str) else value


    @model_validator(mode="after")
    def production_requirements(self):
        if self.app_env != "production":
            return self
        if self.app_debug:
            raise ValueError("APP_DEBUG deve essere false in produzione.")
        database = urlsplit(self.database_url)
        if (
            database.scheme != "postgresql+asyncpg"
            or not database.hostname
            or database.hostname in {"localhost", "127.0.0.1", "::1"}
            or not database.password
            or "local_only_change_me" in self.database_url
        ):
            raise ValueError("DATABASE_URL deve puntare a PostgreSQL remoto con credenziali dedicate.")
        redis = urlsplit(self.redis_url)
        if (
            redis.scheme != "rediss"
            or not redis.hostname
            or redis.hostname in {"localhost", "127.0.0.1", "::1"}
            or not redis.password
            or "local_only_change_me" in self.redis_url
        ):
            raise ValueError("REDIS_URL in produzione deve usare TLS e credenziali dedicate.")
        gateway = urlsplit(self.litellm_base_url)
        if (
            gateway.scheme != "https"
            or not gateway.hostname
            or gateway.hostname in {"localhost", "127.0.0.1", "::1"}
            or len(self.litellm_api_key.get_secret_value()) < 32
        ):
            raise ValueError("LiteLLM in produzione deve usare un endpoint HTTPS interno e una virtual key dedicata.")
        if not self.cors_origins or any(
            not origin.startswith("https://") or "*" in origin
            for origin in self.cors_origins
        ):
            raise ValueError("CORS_ORIGINS in produzione deve contenere soltanto origini HTTPS esplicite.")
        return self


@lru_cache
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
