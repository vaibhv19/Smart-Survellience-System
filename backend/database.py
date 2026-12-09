"""SQLAlchemy 2.0 engine and session factory with required SQLite WAL PRAGMAs."""

from __future__ import annotations

import pathlib

from sqlalchemy import Engine, create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""


def _ensure_sqlite_parent_dir(database_url: str) -> None:
    if not database_url.startswith("sqlite:///"):
        return
    raw_path = database_url.removeprefix("sqlite:///")
    if raw_path in ("", ":memory:"):
        return
    db_file = pathlib.Path(raw_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)


def create_db_engine(database_url: str) -> tuple[Engine, sessionmaker[Session]]:
    """Create SQLAlchemy engine configured for SQLite WAL concurrency or other SQL URLs."""
    is_sqlite = database_url.startswith("sqlite")
    if is_sqlite:
        _ensure_sqlite_parent_dir(database_url)

    connect_args = {"check_same_thread": False} if is_sqlite else {}
    engine = create_engine(
        database_url,
        connect_args=connect_args,
        future=True,
    )

    if is_sqlite:
        @event.listens_for(engine, "connect")
        def _set_sqlite_pragmas(dbapi_connection, _connection_record) -> None:
            cursor = dbapi_connection.cursor()
            cursor.execute("PRAGMA journal_mode = WAL;")
            cursor.execute("PRAGMA synchronous = NORMAL;")
            cursor.execute("PRAGMA foreign_keys = ON;")
            cursor.execute("PRAGMA busy_timeout = 15000;")
            cursor.close()

    session_factory = sessionmaker(
        bind=engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )
    return engine, session_factory


def init_db(engine: Engine) -> None:
    """Create all tables via SQLAlchemy Base.metadata.create_all() (no Alembic)."""
    Base.metadata.create_all(bind=engine)
