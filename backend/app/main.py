"""Alicoins FastAPI application entrypoint."""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.gzip import GZipMiddleware
from fastapi.responses import JSONResponse
from loguru import logger

from app import __version__
from app.api.v1.router import api_router
from app.core.config import settings
from app.core.database import init_db
from app.core.logging import configure_logging


@asynccontextmanager
async def lifespan(_: FastAPI):
    """Startup / shutdown hooks."""
    configure_logging()
    logger.info(f"🚀 {settings.app_name} v{__version__} starting (env={settings.app_env})")

    # Sentry (optional)
    if settings.sentry_dsn:
        import sentry_sdk

        sentry_sdk.init(
            dsn=settings.sentry_dsn,
            traces_sample_rate=0.1,
            environment=settings.app_env,
        )
        logger.info("Sentry initialised")

    # In dev (or when DB is SQLite), auto-create tables. In prod, use Alembic.
    if settings.database_url.startswith("sqlite"):
        init_db()
        logger.info("Tables created (dev mode)")

    yield
    logger.info("👋 Alicoins shutting down")


app = FastAPI(
    title="Alicoins API",
    description=(
        "AliExpress URL in → max Coins discount + cheapest variant + affiliate link out."
    ),
    version=__version__,
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    lifespan=lifespan,
)

# ─── Middleware ──────────────────────────────────────────────────────
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(GZipMiddleware, minimum_size=1024)


# ─── Routers ────────────────────────────────────────────────────────
app.include_router(api_router, prefix="/api/v1")


# ─── Root ───────────────────────────────────────────────────────────
@app.get("/", include_in_schema=False)
def root() -> JSONResponse:
    return JSONResponse(
        {
            "name": settings.app_name,
            "version": __version__,
            "docs": "/docs",
            "health": "/api/v1/health",
        }
    )
