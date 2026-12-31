"""Authentication endpoints (Member 2).

Sign in with a username and password, receive a session token, and send it as
``Authorization: Bearer <token>`` on every protected request. The token is the
only thing that decides the caller's role; see ``backend/app/core/security.py``
for the permission matrix the routes enforce.

- ``POST /api/auth/login``     username + password -> session token
- ``POST /api/auth/logout``    invalidate the token on this request
- ``GET  /api/auth/me``        the signed-in account and its permissions
- ``POST /api/auth/password``  change the account's password
- ``GET  /api/auth/roles``     the role catalogue (public)
"""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Request

from backend.app.core.security import (
    Role,
    bearer_token,
    current_session,
    parse_role,
    permissions_for,
)
from backend.app.schemas.user import (
    LoginRequest,
    LoginResponse,
    MeResponse,
    PasswordChangeRequest,
    UserOut,
)
from backend.app.services import user_store
from backend.app.services.user_store import Session, User, UserStoreError

router = APIRouter(prefix="/api/auth", tags=["auth"])


def _user_out(user: User) -> UserOut:
    role = parse_role(user.role)
    return UserOut(
        id=user.id,
        username=user.username,
        full_name=user.full_name,
        email=user.email,
        role=role.value,
        permissions=permissions_for(role),
    )


@router.get("/roles")
def roles():
    """Every role with the permissions the API enforces for it."""
    return {
        "roles": [
            {"role": role.value, "permissions": permissions_for(role)}
            for role in Role
        ]
    }


@router.post("/login", response_model=LoginResponse)
def login(payload: LoginRequest):
    """Check the password and issue a session token."""
    user = user_store.authenticate(payload.username, payload.password)
    if user is None:
        raise HTTPException(
            status_code=401,
            detail="Incorrect username or password.",
            headers={"WWW-Authenticate": "Bearer"},
        )
    user_store.purge_expired_sessions()
    session = user_store.create_session(user)
    return LoginResponse(
        access_token=session.token,
        expires_at=session.expires_at,
        user=_user_out(user),
    )


@router.post("/logout")
def logout(request: Request):
    """Invalidate the token on this request. Safe to call more than once."""
    token = bearer_token(request)
    revoked = user_store.revoke_session(token) if token else False
    return {
        "detail": "Signed out." if revoked else "No active session on this request.",
        "revoked": revoked,
    }


@router.get("/me", response_model=MeResponse)
def me(session: Session = Depends(current_session)):
    """The signed-in account, its role and what the API lets it do."""
    role = parse_role(session.user.role)
    return MeResponse(
        user=_user_out(session.user),
        role=role.value,
        permissions=permissions_for(role),
        expires_at=session.expires_at,
    )


@router.post("/password")
def change_password(
    payload: PasswordChangeRequest,
    session: Session = Depends(current_session),
):
    """Change the signed-in account's password and sign out its other sessions."""
    user = user_store.authenticate(session.user.username, payload.current_password)
    if user is None:
        raise HTTPException(status_code=400, detail="The current password is incorrect.")
    if payload.current_password == payload.new_password:
        raise HTTPException(
            status_code=400,
            detail="The new password must be different from the current one.",
        )
    try:
        user_store.set_password(user.id, payload.new_password)
    except UserStoreError as error:
        raise HTTPException(status_code=400, detail=str(error))
    revoked = user_store.revoke_user_sessions(user.id, keep_token=session.token)
    return {
        "detail": "Password changed. Other sessions were signed out.",
        "other_sessions_signed_out": revoked,
    }
