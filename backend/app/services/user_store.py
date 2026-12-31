"""Users and login sessions.

Passwords are stored only as argon2 hashes (see ``backend.app.core.passwords``).
A successful login mints an opaque random token; the database keeps only its
SHA-256 digest, so a copy of the database file cannot be replayed as a session.
"""
from __future__ import annotations

import hashlib
import os
import secrets
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

from backend.app.core.passwords import (
    MIN_PASSWORD_LENGTH,
    hash_password,
    needs_rehash,
    verify_password,
)
from backend.app.database.connection import connect

DEFAULT_SESSION_TTL_MINUTES = 480
ROLES = ("Admin", "Business Analyst", "Manager", "Viewer")


@dataclass(frozen=True)
class User:
    id: int
    username: str
    full_name: str
    email: str
    role: str
    is_active: bool
    created_at: str


@dataclass(frozen=True)
class Session:
    token: str
    user: User
    created_at: str
    expires_at: str


class UserStoreError(ValueError):
    """A user could not be created or changed (duplicate name, bad password)."""


def session_ttl() -> timedelta:
    """How long a login token stays valid (INSIGHT360_SESSION_TTL_MINUTES)."""
    raw = os.getenv("INSIGHT360_SESSION_TTL_MINUTES")
    try:
        minutes = int(raw) if raw else DEFAULT_SESSION_TTL_MINUTES
    except ValueError:
        minutes = DEFAULT_SESSION_TTL_MINUTES
    return timedelta(minutes=max(1, minutes))


def _now() -> datetime:
    return datetime.now(timezone.utc)


def _iso(moment: datetime) -> str:
    return moment.astimezone(timezone.utc).isoformat(timespec="seconds")


def _parse(value: str) -> datetime:
    moment = datetime.fromisoformat(value)
    if moment.tzinfo is None:
        moment = moment.replace(tzinfo=timezone.utc)
    return moment


def hash_token(token: str) -> str:
    """The digest stored for a session token."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def _to_user(row) -> User:
    return User(
        id=row["id"],
        username=row["username"],
        full_name=row["full_name"],
        email=row["email"],
        role=row["role"],
        is_active=bool(row["is_active"]),
        created_at=row["created_at"],
    )


def get_user_by_username(username: str) -> User | None:
    with connect() as connection:
        row = connection.execute(
            "SELECT * FROM users WHERE username = ?", (username.strip(),)
        ).fetchone()
    return _to_user(row) if row else None


def get_user(user_id: int) -> User | None:
    with connect() as connection:
        row = connection.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return _to_user(row) if row else None


def list_users() -> list[User]:
    with connect() as connection:
        rows = connection.execute("SELECT * FROM users ORDER BY username").fetchall()
    return [_to_user(row) for row in rows]


def create_user(
    username: str,
    password: str,
    role: str,
    full_name: str = "",
    email: str = "",
) -> User:
    """Add an account. Raises UserStoreError for a duplicate name or weak input."""
    username = (username or "").strip()
    if not username:
        raise UserStoreError("A username is required.")
    if role not in ROLES:
        raise UserStoreError(f"Unknown role '{role}'. Valid roles: {', '.join(ROLES)}.")
    if len(password or "") < MIN_PASSWORD_LENGTH:
        raise UserStoreError(
            f"The password must be at least {MIN_PASSWORD_LENGTH} characters long."
        )
    if get_user_by_username(username) is not None:
        raise UserStoreError(f"The username '{username}' is already taken.")

    now = _iso(_now())
    with connect() as connection:
        cursor = connection.execute(
            """
            INSERT INTO users
                (username, full_name, email, role, password_hash, is_active,
                 created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, 1, ?, ?)
            """,
            (username, full_name, email, role, hash_password(password), now, now),
        )
        user_id = int(cursor.lastrowid)
    created = get_user(user_id)
    assert created is not None
    return created


def set_password(user_id: int, new_password: str) -> None:
    """Replace an account's password hash."""
    if len(new_password or "") < MIN_PASSWORD_LENGTH:
        raise UserStoreError(
            f"The password must be at least {MIN_PASSWORD_LENGTH} characters long."
        )
    with connect() as connection:
        connection.execute(
            "UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?",
            (hash_password(new_password), _iso(_now()), user_id),
        )


def set_active(user_id: int, active: bool) -> None:
    with connect() as connection:
        connection.execute(
            "UPDATE users SET is_active = ?, updated_at = ? WHERE id = ?",
            (1 if active else 0, _iso(_now()), user_id),
        )


def authenticate(username: str, password: str) -> User | None:
    """The user when the credentials are right, otherwise None."""
    user = get_user_by_username(username or "")
    if user is None:
        # Spend the same hashing time as a real check so a wrong username and a
        # wrong password are indistinguishable by timing.
        verify_password(password or "", _DUMMY_HASH)
        return None
    with connect() as connection:
        row = connection.execute(
            "SELECT password_hash FROM users WHERE id = ?", (user.id,)
        ).fetchone()
    if row is None or not verify_password(password or "", row["password_hash"]):
        return None
    if not user.is_active:
        return None
    if needs_rehash(row["password_hash"]):
        with connect() as connection:
            connection.execute(
                "UPDATE users SET password_hash = ?, updated_at = ? WHERE id = ?",
                (hash_password(password), _iso(_now()), user.id),
            )
    return user


def create_session(user: User, ttl: timedelta | None = None) -> Session:
    """Mint a login token for a user."""
    token = secrets.token_urlsafe(32)
    now = _now()
    expires = now + (ttl if ttl is not None else session_ttl())
    with connect() as connection:
        connection.execute(
            """
            INSERT INTO sessions (token_hash, user_id, created_at, expires_at, revoked_at)
            VALUES (?, ?, ?, ?, NULL)
            """,
            (hash_token(token), user.id, _iso(now), _iso(expires)),
        )
    return Session(token=token, user=user, created_at=_iso(now), expires_at=_iso(expires))


def resolve_session(token: str) -> Session | None:
    """The live session for a token, or None when unknown, expired or revoked."""
    if not token:
        return None
    with connect() as connection:
        row = connection.execute(
            """
            SELECT s.created_at AS session_created_at,
                   s.expires_at AS expires_at,
                   s.revoked_at AS revoked_at,
                   u.id AS id,
                   u.username AS username,
                   u.full_name AS full_name,
                   u.email AS email,
                   u.role AS role,
                   u.is_active AS is_active,
                   u.created_at AS user_created_at
            FROM sessions s
            JOIN users u ON u.id = s.user_id
            WHERE s.token_hash = ?
            """,
            (hash_token(token),),
        ).fetchone()
    if row is None or row["revoked_at"] is not None:
        return None
    if _parse(row["expires_at"]) <= _now():
        return None
    user = User(
        id=row["id"],
        username=row["username"],
        full_name=row["full_name"],
        email=row["email"],
        role=row["role"],
        is_active=bool(row["is_active"]),
        created_at=row["user_created_at"],
    )
    if not user.is_active:
        return None
    return Session(
        token=token,
        user=user,
        created_at=row["session_created_at"],
        expires_at=row["expires_at"],
    )


def revoke_session(token: str) -> bool:
    """Invalidate one token. True when a live session was revoked."""
    if not token:
        return False
    with connect() as connection:
        cursor = connection.execute(
            "UPDATE sessions SET revoked_at = ? WHERE token_hash = ? AND revoked_at IS NULL",
            (_iso(_now()), hash_token(token)),
        )
        return cursor.rowcount > 0


def revoke_user_sessions(user_id: int, keep_token: str | None = None) -> int:
    """Invalidate every live token for a user, optionally keeping one."""
    keep = hash_token(keep_token) if keep_token else None
    with connect() as connection:
        if keep is None:
            cursor = connection.execute(
                "UPDATE sessions SET revoked_at = ? WHERE user_id = ? AND revoked_at IS NULL",
                (_iso(_now()), user_id),
            )
        else:
            cursor = connection.execute(
                """
                UPDATE sessions SET revoked_at = ?
                WHERE user_id = ? AND revoked_at IS NULL AND token_hash != ?
                """,
                (_iso(_now()), user_id, keep),
            )
        return cursor.rowcount


def purge_expired_sessions() -> int:
    """Delete sessions that can no longer be used."""
    with connect() as connection:
        cursor = connection.execute(
            "DELETE FROM sessions WHERE expires_at <= ?", (_iso(_now()),)
        )
        return cursor.rowcount


# A throwaway hash used to keep a failed username check as slow as a real one.
_DUMMY_HASH = hash_password("insight360-dummy-password")
