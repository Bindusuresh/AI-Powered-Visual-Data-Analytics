"""Role-based access control (Member 2).

Four roles mirror the React client: Admin, Business Analyst, Manager and Viewer.
The caller's role arrives in the ``X-User-Role`` header, which the React app
sends from the signed-in session. A route declares the permission it needs and
the request is refused with 403 when the role does not hold it.

This is the platform's authorisation layer, not a full identity provider: the
header is a demo-scope identity (see docs/API/rbac.md). Set DEFAULT_USER_ROLE to
change the role assumed when no header is sent.
"""
import os
from enum import Enum
from typing import Iterable

from fastapi import Depends, Header, HTTPException, Request
from fastapi.responses import JSONResponse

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

DEFAULT_ROLE = os.getenv("DEFAULT_USER_ROLE", Role.BUSINESS_ANALYST.value)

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


def parse_role(value: str | None) -> Role:
    """The caller's role, defaulting when the client sends no header."""
    if value is None or not value.strip():
        value = DEFAULT_ROLE
    try:
        return Role(value.strip())
    except ValueError:
        valid = ", ".join(role.value for role in Role)
        raise HTTPException(
            status_code=400,
            detail=f"Unknown role '{value}'. Valid roles: {valid}.",
        )


def permissions_for(role: Role) -> list:
    """Sorted permission list for a role, so clients can render it directly."""
    return sorted(ROLE_PERMISSIONS[role])


def current_role(x_user_role: str | None = Header(default=None, alias="X-User-Role")) -> Role:
    """FastAPI dependency: the role on this request."""
    return parse_role(x_user_role)


def require(*needed: str):
    """Dependency factory: the request needs every listed permission."""

    def dependency(role: Role = Depends(current_role)) -> Role:
        resolved = role
        missing = [permission for permission in needed if permission not in ROLE_PERMISSIONS[resolved]]
        if missing:
            raise HTTPException(
                status_code=403,
                detail=(
                    f"Role '{resolved.value}' is not allowed to use "
                    f"{', '.join(missing)}."
                ),
            )
        return resolved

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
    """Middleware: refuse requests whose role lacks the route's permission."""
    permission = required_permission(request.url.path)
    if permission is not None:
        try:
            role = parse_role(request.headers.get("X-User-Role"))
        except HTTPException as exc:
            return JSONResponse({"detail": exc.detail}, status_code=exc.status_code)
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
