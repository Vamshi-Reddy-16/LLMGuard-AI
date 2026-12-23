"""Database configuration and health primitives.

The application currently keeps its mature SQLite repositories for the offline
mode.  This module provides the shared SQLAlchemy 2.x engine boundary used by
new infrastructure code and makes the configured target explicit.  Existing
SQLite repositories remain the compatibility path until a migration has been
validated against PostgreSQL.
"""
from __future__ import annotations

import os
from dataclasses import dataclass
from typing import Any

try:
    from sqlalchemy import create_engine, text
    from sqlalchemy.engine import Engine
except ImportError:  # optional in very small legacy environments
    create_engine = None  # type: ignore[assignment]
    text = None  # type: ignore[assignment]
    Engine = Any  # type: ignore[misc,assignment]


def database_url() -> str:
    configured = os.getenv("DATABASE_URL", "")
    if configured:
        return configured
    path = os.getenv("LLMGUARD_DB_PATH", "llmguard.sqlite3")
    return f"sqlite:///{path}"


def _safe_url(url: str) -> str:
    if "://" not in url:
        return url
    scheme, rest = url.split("://", 1)
    if "@" in rest and ":" in rest.split("@", 1)[0]:
        rest = "***:***@" + rest.split("@", 1)[1]
    return f"{scheme}://{rest}"


@dataclass(frozen=True)
class DatabaseStatus:
    configured_url: str
    engine: str
    available: bool
    detail: str


def make_engine(url: str | None = None) -> Engine:
    if create_engine is None:
        raise RuntimeError("SQLAlchemy is not installed; install backend requirements")
    target = url or database_url()
    kwargs: dict[str, Any] = {"future": True, "pool_pre_ping": True}
    if target.startswith("sqlite"):
        kwargs["connect_args"] = {"check_same_thread": False}
    else:
        kwargs.update(pool_size=int(os.getenv("DB_POOL_SIZE", "5")), max_overflow=int(os.getenv("DB_MAX_OVERFLOW", "10")))
    return create_engine(target, **kwargs)


def health(url: str | None = None) -> DatabaseStatus:
    target = url or database_url()
    engine_name = target.split(":", 1)[0]
    try:
        engine = make_engine(target)
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))
        engine.dispose()
        return DatabaseStatus(_safe_url(target), engine_name, True, "connection ok")
    except Exception as exc:  # diagnostics must not leak connection strings
        return DatabaseStatus(_safe_url(target), engine_name, False, type(exc).__name__)
