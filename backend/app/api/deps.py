"""FastAPI dependencies."""

from __future__ import annotations

from app.core.database import get_db  # re-export

__all__ = ["get_db"]
