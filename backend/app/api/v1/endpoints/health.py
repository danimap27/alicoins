"""Healthcheck and meta endpoints."""

from __future__ import annotations

from fastapi import APIRouter

from app.core.config import settings

router = APIRouter(tags=["health"])


@router.get("/health", summary="Liveness probe")
def health() -> dict:
    return {
        "status": "ok",
        "app": settings.app_name,
        "version": settings.app_version,
        "env": settings.app_env,
        "has_ae_credentials": settings.has_aliexpress_credentials,
    }


@router.get("/version", summary="App version")
def version() -> dict:
    return {"version": settings.app_version, "name": settings.app_name}
