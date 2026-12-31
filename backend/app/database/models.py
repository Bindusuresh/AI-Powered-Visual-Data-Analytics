"""Schema for the user store: accounts and their login sessions.

Two tables. ``users`` holds one row per account with an argon2 password hash
and one of the four platform roles. ``sessions`` holds the digest of each
issued login token with its expiry and revocation time, so signing out or
expiring a session takes effect immediately on the server.
"""
from __future__ import annotations

import os
from datetime import datetime, timezone

from backend.app.core.passwords import hash_password
from backend.app.database.connection import connect

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            INTEGER PRIMARY KEY AUTOINCREMENT,
    username      TEXT    NOT NULL UNIQUE COLLATE NOCASE,
    full_name     TEXT    NOT NULL DEFAULT '',
    email         TEXT    NOT NULL DEFAULT '',
    role          TEXT    NOT NULL,
    password_hash TEXT    NOT NULL,
    is_active     INTEGER NOT NULL DEFAULT 1,
    created_at    TEXT    NOT NULL,
    updated_at    TEXT    NOT NULL
);

CREATE TABLE IF NOT EXISTS sessions (
    token_hash TEXT    PRIMARY KEY,
    user_id    INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    created_at TEXT    NOT NULL,
    expires_at TEXT    NOT NULL,
    revoked_at TEXT
);

CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_sessions_expiry ON sessions(expires_at);
"""

# One demo account per role, so the platform can be shown live. The same
# credentials are listed in the README and on the React login page.
DEMO_ACCOUNTS = (
    {
        "username": "admin",
        "full_name": "Admin Demo",
        "email": "admin@insight360.demo",
        "role": "Admin",
        "password": "Admin@123",
    },
    {
        "username": "analyst",
        "full_name": "Analyst Demo",
        "email": "analyst@insight360.demo",
        "role": "Business Analyst",
        "password": "Analyst@123",
    },
    {
        "username": "manager",
        "full_name": "Manager Demo",
        "email": "manager@insight360.demo",
        "role": "Manager",
        "password": "Manager@123",
    },
    {
        "username": "viewer",
        "full_name": "Viewer Demo",
        "email": "viewer@insight360.demo",
        "role": "Viewer",
        "password": "Viewer@123",
    },
)


def seed_enabled() -> bool:
    """Demo accounts are seeded unless INSIGHT360_SEED_DEMO_USERS is 0."""
    return os.getenv("INSIGHT360_SEED_DEMO_USERS", "1").strip().lower() not in {
        "0",
        "false",
        "no",
        "off",
    }


def seed_demo_users() -> int:
    """Create any missing demo account. Returns how many were created.

    Existing accounts are never touched, so a password changed through the API
    survives a restart.
    """
    created = 0
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with connect() as connection:
        for account in DEMO_ACCOUNTS:
            exists = connection.execute(
                "SELECT 1 FROM users WHERE username = ?", (account["username"],)
            ).fetchone()
            if exists:
                continue
            connection.execute(
                """
                INSERT INTO users
                    (username, full_name, email, role, password_hash, is_active,
                     created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, 1, ?, ?)
                """,
                (
                    account["username"],
                    account["full_name"],
                    account["email"],
                    account["role"],
                    hash_password(account["password"]),
                    now,
                    now,
                ),
            )
            created += 1
    return created


def init_db(seed: bool | None = None) -> None:
    """Create the tables if they are missing and seed the demo accounts."""
    with connect() as connection:
        connection.executescript(SCHEMA)
    if seed is None:
        seed = seed_enabled()
    if seed:
        seed_demo_users()
