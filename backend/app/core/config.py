"""Application settings, loaded from environment variables / .env file."""

from __future__ import annotations

from functools import lru_cache
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ─── App ────────────────────────────────────────────
    app_env: Literal["development", "staging", "production", "test"] = "development"
    app_name: str = "alicoins"
    app_version: str = "0.1.0"
    app_host: str = "0.0.0.0"
    app_port: int = 8000
    app_debug: bool = True
    app_base_url: str = "http://localhost:8000"
    frontend_base_url: str = "http://localhost:8080"

    # ─── Database ───────────────────────────────────────
    # Use the sync URL as the default. The async stack is unstable with
    # aiosqlite, so we run sync queries in a thread pool (FastAPI does this
    # transparently for `def` endpoints).
    database_url: str = Field(
        default="postgresql+psycopg2://alicoins:changeme@postgres:5432/alicoins",
        description="SQLAlchemy database URL.",
    )

    # ─── Redis + Celery ─────────────────────────────────
    redis_url: str = "redis://redis:6379/0"
    celery_broker_url: str = "redis://redis:6379/0"
    celery_result_backend: str = "redis://redis:6379/1"

    # ─── AliExpress Affiliate API ───────────────────────
    aliexpress_app_key: str = ""
    aliexpress_app_secret: str = ""
    aliexpress_tracking_id: str = ""
    aliexpress_currency: str = "EUR"
    aliexpress_language: str = "ES"

    # ─── Scraper ────────────────────────────────────────
    scraper_proxy_url: str = ""
    scraper_user_agent: str = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    )
    scraper_headless: bool = True
    scraper_timeout_ms: int = 30_000

    # ─── Email ──────────────────────────────────────────
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = "alicoins@example.com"

    # ─── Monitoring ─────────────────────────────────────
    log_level: str = "INFO"
    sentry_dsn: str = ""

    # ─── CORS ───────────────────────────────────────────
    cors_origins: str = Field(
        default="http://localhost:8080,http://localhost:3000",
        description="Comma-separated list of allowed origins.",
    )

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]

    # ─── Affiliate / tracking ───────────────────────────
    redirect_via_click_id: bool = True
    click_id_salt: str = "change_this_in_prod"

    # ─── AliExpress Affiliate API ──────────────────────
    aliexpress_app_key: str = ""
    aliexpress_app_secret: str = ""
    aliexpress_tracking_id: str = ""
    aliexpress_language: str = "EN"
    aliexpress_currency: str = "EUR"
    aliexpress_ship_to_country: str = "ES"

    # ─── Scraper (Playwright) ──────────────────────────
    scraper_proxy_url: str = ""
    scraper_user_agent: str = (
        "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
    )
    scraper_headless: bool = True
    scraper_timeout_ms: int = 30_000

    # ─── Email (alertas de precio) ─────────────────────
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    smtp_from: str = ""

    @property
    def is_production(self) -> bool:
        return self.app_env == "production"

    @property
    def is_test(self) -> bool:
        return self.app_env == "test"

    @property
    def has_aliexpress_credentials(self) -> bool:
        return bool(
            self.aliexpress_app_key
            and self.aliexpress_app_secret
            and self.aliexpress_tracking_id
        )


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()


# Singleton para uso directo
settings = get_settings()
