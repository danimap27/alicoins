"""v1 API router aggregator."""

from __future__ import annotations

from fastapi import APIRouter

from app.api.v1.endpoints import alerts, clicks, health, products

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(products.router)
api_router.include_router(alerts.router)
api_router.include_router(clicks.router)
