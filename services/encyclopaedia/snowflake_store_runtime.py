"""Resource-safe runtime wrapper for the immutable Snowflake v0.11.0 source.

The recovered source archive remains byte-for-byte untouched. Its sqlite3
connection context managers commit/rollback but do not close connections.
This subclass preserves the public KnowledgeObjectStore API while ensuring
connections close when the existing connection context blocks exit.
"""
from __future__ import annotations

import sqlite3

from dingoos_ai_math.object_store import KnowledgeObjectStore


class _ClosingSQLiteConnection(sqlite3.Connection):
    def __exit__(self, exc_type, exc_value, traceback):
        try:
            return super().__exit__(exc_type, exc_value, traceback)
        finally:
            self.close()


class ClosingKnowledgeObjectStore(KnowledgeObjectStore):
    """Drop-in store subclass that closes each SQLite connection on context exit."""

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            self.db_path, timeout=30, factory=_ClosingSQLiteConnection
        )
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys=ON")
        conn.execute("PRAGMA journal_mode=WAL")
        conn.execute("PRAGMA synchronous=FULL")
        return conn
