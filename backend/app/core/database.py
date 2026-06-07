"""SQLAlchemy sync engine + session factory.

We use the sync stack (not async) because:
1. aiosqlite + greenlet has stability issues in our environment.
2. FastAPI handles sync DB calls in a thread pool just fine.
3. Simpler mental model: one event loop, no coroutine hygiene.
"""

from __future__ import annotations

from collections.abc import Generator

from sqlalchemy import BigInteger, Integer, create_engine
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import settings


class Base(DeclarativeBase):
    """Declarative base for all ORM models."""


# Auto-increment primary key that works on both PostgreSQL (BigInteger) and
# SQLite (which doesn't autoincrement BigInteger reliably).
BigIntPK = BigInteger().with_variant(Integer(), "sqlite")


# Ensure all models are registered with Base.metadata before creating the engine.
from app import models  # noqa: E402, F401  (imports all ORM models)


def _engine_kwargs() -> dict:
    url = settings.database_url
    is_sqlite = url.startswith("sqlite")
    kwargs: dict = {
        "echo": settings.app_debug,
    }
    if not is_sqlite:
        kwargs["pool_size"] = 10
        kwargs["max_overflow"] = 20
        kwargs["pool_pre_ping"] = True
    return kwargs


engine = create_engine(settings.database_url, **_engine_kwargs())

SessionLocal = sessionmaker(
    bind=engine,
    class_=Session,
    expire_on_commit=False,
    autoflush=False,
)


def get_db() -> Generator[Session, None, None]:
    """FastAPI dependency: yield a sync session, ensure close."""
    session = SessionLocal()
    try:
        yield session
    except Exception:
        session.rollback()
        raise
    finally:
        session.close()


def init_db() -> None:
    """Create tables if they don't exist (dev only; prod uses Alembic)."""
    Base.metadata.create_all(bind=engine)
