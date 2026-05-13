from __future__ import annotations

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    app_name: str = "学生成绩分析系统 API"
    app_version: str = "v6.1"
    app_env: str = "development"
    cors_origins: list[str] = Field(default_factory=lambda: ["*"])
    api_key_enabled: bool = False
    api_key: str | None = None
    jwt_secret_key: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 720
    jwt_refresh_expire_minutes: int = 10080
    auth_users_file: str = "auth/users.yaml"

    postgres_host: str = "postgres"
    postgres_port: int = 5432
    postgres_db: str = "student_score"
    postgres_user: str = "postgres"
    postgres_password: str = "postgres"
    postgres_echo: bool = False
    sqlalchemy_pool_size: int = 10
    sqlalchemy_max_overflow: int = 20

    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "redis://redis:6379/1"
    celery_result_backend: str = "redis://redis:6379/2"

    ai_provider: str = "kimi"
    openai_api_key: str | None = None
    openai_base_url: str | None = None
    openai_model: str = "gpt-4.1-mini"
    kimi_api_key: str | None = None
    kimi_base_url: str = "https://api.moonshot.cn/v1"
    kimi_model: str = "moonshot-v1-8k"

    @property
    def database_url(self) -> str:
        return (
            "postgresql+psycopg2://"
            f"{self.postgres_user}:{self.postgres_password}@"
            f"{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )


@lru_cache
def get_settings() -> Settings:
    return Settings()
