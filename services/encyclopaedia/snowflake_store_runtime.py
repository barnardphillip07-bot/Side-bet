"""Resource-safe runtime wrapper for the immutable Snowflake v0.11.0 source.

The recovered archive is not modified. The upstream SQLite context manager
commits/rolls back but does not close connections; this wrapper closes each
connection on context exit. The source package is loaded only in deployments
that explicitly provide the recovered package on PYTHONPATH.
"""
from __future__ import annotations

import sqlite3
from pathlib import Path

try:
    from dingoos_ai_math.object_store import KnowledgeObjectStore as _BaseStore
except ModuleNotFoundError as exc:
    if exc.name != "dingoos_ai_math":
        raise

    class _BaseStore:
        def __init__(self, *args, **kwargs):
            raise RuntimeError(
                "Knowledge Snowflake v0.11.0 source package is required at runtime"
            )


class _ClosingSQLiteConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()


def connect_sqlite(db_path: str | Path) -> sqlite3.Connection:
    """Open a Snowflake-compatible SQLite connection that closes on context exit."""
    conn = sqlite3.connect(
        db_path, timeout=30, factory=_ClosingSQLiteConnection
    )
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys=ON")
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA synchronous=FULL")
    return conn


class ClosingKnowledgeObjectStore(_BaseStore):
    """Drop-in store subclass preserving the recovered public object-store API."""

    def _connect(self) -> sqlite3.Connection:
        return connect_sqlite(self.db_path)
