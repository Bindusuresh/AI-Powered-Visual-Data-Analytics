"""SQLite connection for the user store.

INSIGHT 360 keeps its users and login sessions in a small SQLite file so a
single API process (including ``uvicorn --reload``) can persist logins without
a database server. Point ``INSIGHT360_DB_PATH`` somewhere else to move the
file; the test suite points it at a temporary directory.
"""
from __future__ import annotations

import contextlib
import os
import sqlite3
from pathlib import Path

_REPO_ROOT = Path(__file__).resolve().parents[3]
DEFAULT_DATABASE_PATH = _REPO_ROOT / "data" / "insight360.db"


def database_path() -> str:
    """The SQLite file in use: ``INSIGHT360_DB_PATH`` or ``data/insight360.db``."""
    configured = os.getenv("INSIGHT360_DB_PATH")
    if configured:
        return configured
    return str(DEFAULT_DATABASE_PATH)


@contextlib.contextmanager
def connect(path: str | None = None):
    """Open a connection, commit on success and always close it."""
    target = path or database_path()
    if target != ":memory:":
        Path(target).parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(target, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    try:
        yield connection
        connection.commit()
    except Exception:
        connection.rollback()
        raise
    finally:
        connection.close()
