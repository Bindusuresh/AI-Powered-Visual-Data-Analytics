"""Authentication and role-based access control (Member 2).

Four roles mirror the React client: Admin, Business Analyst, Manager and Viewer.
A caller signs in at ``POST /api/auth/login`` and receives an opaque session
token; every protected request carries it as ``Authorization: Bearer <token>``.
The role is read from the account behind that token - never from anything the
client can set for itself - and a route refuses the request with 403 when the
role does not hold the permission it needs.

Sessions live in the user store (``backend.app.services.user_store``), so
signing out or a password change invalidates a token on the server at once.
The permission matrix below is the one the platform shipped with; only the way
the role is resolved has changed.
"""
from __future__ import annotations

from enum import Enum

from fastapi import Depends, HTTPException, Request
from fastapi.responses import JSONResponse

from backend.app.services.user_store import Session, resolve_session

DATASET_READ = "dataset:read"
DATASET_WRITE = "dataset:write"
ANALYTICS_READ = "analytics:read"
VISUALIZATION_READ = "visualization:read"
ML_RUN = "ml:run"
AI_USE = "ai:use"
REPORT_READ = "report:read"
REPORT_EXPORT = "report:export"
SETTINGS_VIEW = "settings:view"

PERMISSIONS = (
    DATASET_READ,
    DATASET_WRITE,
    ANALYTICS_READ,
    VISUALIZATION_READ,
    ML_RUN,
    AI_USE,
    REPORT_READ,
    REPORT_EXPORT,
    SETTINGS_VIEW,
)


class Role(str, Enum):
    ADMIN = "Admin"
    BUSINESS_ANALYST = "Business Analyst"
    MANAGER = "Manager"
    VIEWER = "Viewer"


ROLE_PERMISSIONS = {
    Role.ADMIN: set(PERMISSIONS),
    Role.BUSINESS_ANALYST: {
        DATASET_READ,
        DATASET_WRITE,
        ANALYTICS_READ,
        VISUALIZATION_READ,
        ML_RUN,
        AI_USE,
        REPORT_READ,
        REPORT_EXPORT,
        SETTINGS_VIEW,
    },
    Role.MANAGER: {
        DATASET_READ,
        ANALYTICS_READ,
        VISUALIZATION_READ,
        REPORT_READ,
        REPORT_EXPORT,
    },
    Role.VIEWER: {
        DATASET_READ,
        REPORT_READ,
    },
}

# Longest matching prefix wins, so /api/reports/export can need a stronger
# permission than /api/reports.
ROUTE_PERMISSIONS = (
    ("/api/agent/chat", AI_USE),
    ("/api/analytics", ANALYTICS_READ),
    ("/api/visualization", VISUALIZATION_READ),
    ("/api/dashboard", VISUALIZATION_READ),
    ("/api/ml", ML_RUN),
    ("/api/preprocessing", DATASET_WRITE),
    ("/api/datasets/validate", DATASET_WRITE),
    ("/api/intelligence/anomalies", AI_USE),
    ("/api/intelligence/explain", AI_USE),
    ("/api/reports/export", REPORT_EXPORT),
    ("/api/reports", REPORT_READ),
    ("/api/settings", SETTINGS_VIEW),
    ("/api/ml/train", ML_RUN),
)

BEARER_PREFIX = "bearer "

NOT_AUTHENTICATED = (
    "Authentication required. Sign in at POST /api/auth/login and send the "
    "token as 'Authorization: Bearer <token>'."
)
SESSION_INVALID = "This session is invalid or has expired. Sign in again."
ROLE_HEADER_RETIRED = (
    "The X-User-Role header is no longer accepted: the role now comes from the "
    "signed-in account. Sign in at POST /api/auth/login and send the token as "
    "'Authorization: Bearer <token>'."
)


def parse_role(value: str) -> Role:
    """A role from its name, with a 400 for anything unknown."""
    try:
        return Role(str(value).strip())
    except ValueError:
        valid = ", ".join(role.value for role in Role)
        raise HTTPException(
            status_code=400,
            detail=f"Unknown role '{value}'. Valid roles: {valid}.",
        )


def permissions_for(role: Role) -> list:
    """Sorted permission list for a role, so clients can render it directly."""
    return sorted(ROLE_PERMISSIONS[role])


def bearer_token(request: Request) -> str | None:
    """The token on an Authorization: Bearer header, if one was sent."""
    header = request.headers.get("Authorization") or ""
    if not header.lower().startswith(BEARER_PREFIX):
        return None
    token = header[len(BEARER_PREFIX):].strip()
    return token or None


def session_for_request(request: Request) -> Session | None:
    """The live session behind a request's bearer token, if any."""
    token = bearer_token(request)
    if not token:
        return None
    return resolve_session(token)


def unauthenticated_detail(request: Request) -> str:
    """Why a request has no session: no token, a retired header, or a dead token."""
    if bearer_token(request):
        return SESSION_INVALID
    if request.headers.get("X-User-Role"):
        return ROLE_HEADER_RETIRED
    return NOT_AUTHENTICATED


def unauthenticated_response(request: Request) -> JSONResponse:
    """The 401 for a request with no usable token."""
    return JSONResponse(
        {"detail": unauthenticated_detail(request)},
        status_code=401,
        headers={"WWW-Authenticate": "Bearer"},
    )


def current_session(request: Request) -> Session:
    """FastAPI dependency: the signed-in session on this request."""
    session = session_for_request(request)
    if session is None:
        raise HTTPException(
            status_code=401,
            detail=unauthenticated_detail(request),
            headers={"WWW-Authenticate": "Bearer"},
        )
    return session


def current_role(session: Session = Depends(current_session)) -> Role:
    """FastAPI dependency: the role of the signed-in account."""
    return parse_role(session.user.role)


def require(*needed: str):
    """Dependency factory: the request needs every listed permission."""

    def dependency(role: Role = Depends(current_role)) -> Role:
        missing = [permission for permission in needed if permission not in ROLE_PERMISSIONS[role]]
        if missing:
            raise HTTPException(
                status_code=403,
                detail=(
                    f"Role '{role.value}' is not allowed to use "
                    f"{', '.join(missing)}."
                ),
            )
        return role

    return dependency


def required_permission(path: str) -> str | None:
    """The permission a request path needs, if any."""
    best = None
    for prefix, permission in ROUTE_PERMISSIONS:
        if path == prefix or path.startswith(prefix + "/") or path.startswith(prefix + "."):
            if best is None or len(prefix) > len(best[0]):
                best = (prefix, permission)
    return best[1] if best else None


async def enforce_route_permission(request: Request, call_next):
    """Middleware: refuse requests without a session, or whose role lacks the
    permission the route needs."""
    permission = required_permission(request.url.path)
    if permission is not None:
        session = session_for_request(request)
        if session is None:
            return unauthenticated_response(request)
        role = parse_role(session.user.role)
        if permission not in ROLE_PERMISSIONS[role]:
            return JSONResponse(
                {
                    "detail": (
                        f"Role '{role.value}' is not allowed to use {permission}."
                    )
                },
                status_code=403,
            )
    return await call_next(request)
