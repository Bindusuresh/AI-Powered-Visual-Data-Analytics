"""Authentication and role endpoints (Member 2).

The platform authorises by role (see backend/app/core/security.py): the React
client sends X-User-Role and these routes expose the role catalogue and the
caller's own permissions so the UI can render exactly what the API enforces.
"""
from fastapi import APIRouter, Depends

from backend.app.core.security import Role, current_role, permissions_for

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.get("/roles")
def roles():
    """Every role with the permissions the API enforces for it."""
    return {
        "roles": [
            {"role": role.value, "permissions": permissions_for(role)}
            for role in Role
        ]
    }


@router.get("/me")
def me(role: Role = Depends(current_role)):
    """The role on this request and what it may do."""
    return {"role": role.value, "permissions": permissions_for(role)}
