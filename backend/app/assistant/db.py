"""Isolated SQLite database for agent state.

The agent system deliberately uses its own database file so that no schema
migration is applied to the audited main application database. Agent tools may
still read/write authorised main-application data through SQLAlchemy sessions,
but conversations, runs, approvals, audit events and the knowledge index live
here.
"""

from __future__ import annotations

import threading
from pathlib import Path
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.assistant.settings import assistant_settings

_PROTECTED_NAMES = frozenset(
    {
        "opportunity.db",
        "opportunity.db.bak",
        "pilot_live.db",
        "qa_sec013.db",
    }
)


class AgentBase(DeclarativeBase):
    """Declarative base for agent-only tables."""


_engine = None
_session_factory: sessionmaker[Session] | None = None
_lock = threading.Lock()


def _validate_db_path(path: Path) -> Path:
    if path.name.lower() in _PROTECTED_NAMES:
        raise ValueError("Agent database cannot use a protected main-application database filename.")
    if path.suffix.lower() not in (".db", ".sqlite", ".sqlite3"):
        raise ValueError("Agent database path must use a .db/.sqlite/.sqlite3 extension.")
    return path


def get_agent_engine():
    global _engine, _session_factory
    if _engine is None:
        with _lock:
            if _engine is None:
                path = _validate_db_path(assistant_settings.resolved_db_path)
                path.parent.mkdir(parents=True, exist_ok=True)
                engine = create_engine(
                    f"sqlite:///{path.as_posix()}",
                    connect_args={"check_same_thread": False},
                    future=True,
                )

                @event.listens_for(engine, "connect")
                def _set_sqlite_pragma(dbapi_connection, _record):  # pragma: no cover - trivial
                    cursor = dbapi_connection.cursor()
                    try:
                        cursor.execute("PRAGMA journal_mode=WAL")
                        cursor.execute("PRAGMA foreign_keys=ON")
                        cursor.execute("PRAGMA busy_timeout=5000")
                    finally:
                        cursor.close()

                from app.assistant import models as _models  # noqa: F401 - register tables

                AgentBase.metadata.create_all(bind=engine)
                _engine = engine
                _session_factory = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)
    return _engine


def get_agent_session_factory() -> sessionmaker[Session]:
    get_agent_engine()
    assert _session_factory is not None
    return _session_factory


def get_agent_db() -> Generator[Session, None, None]:
    factory = get_agent_session_factory()
    db = factory()
    try:
        yield db
    finally:
        db.close()


def reset_agent_engine_for_tests(db_path: str) -> None:
    """Testing helper: dispose and rebuild the engine against a new path.

    Not used by production code. Keeps tests isolated from the real agent DB.
    """
    global _engine, _session_factory
    with _lock:
        if _engine is not None:
            _engine.dispose()
        _engine = None
        _session_factory = None
        assistant_settings.DB_PATH = db_path
