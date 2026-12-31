"""Password hashing for the user store.

Passwords are stored as argon2id hashes (``argon2-cffi``): a one-way, salted
hash with a tunable work factor. Nothing in the platform can turn a stored hash
back into the password, and a plain-text or base64 form is never written
anywhere.
"""
from __future__ import annotations

from argon2 import PasswordHasher
from argon2.exceptions import InvalidHashError, VerificationError

# Library defaults: argon2id, 64 MiB memory, 3 passes, 4 lanes, 16-byte salt.
_hasher = PasswordHasher()

MIN_PASSWORD_LENGTH = 8


def hash_password(password: str) -> str:
    """The argon2id hash to store for ``password``."""
    if not password:
        raise ValueError("A password is required.")
    return _hasher.hash(password)


def verify_password(password: str, password_hash: str) -> bool:
    """True when ``password`` matches the stored hash."""
    try:
        return _hasher.verify(password_hash, password)
    except (VerificationError, InvalidHashError):
        return False


def needs_rehash(password_hash: str) -> bool:
    """True when the hash uses weaker parameters than the current ones."""
    try:
        return _hasher.check_needs_rehash(password_hash)
    except InvalidHashError:
        return True
