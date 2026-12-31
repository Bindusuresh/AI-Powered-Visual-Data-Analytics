"""Role-based access control tests (Member 2).

The API enforces the four roles the React client uses. These tests pin the
role catalogue, the permission each role carries, and that protected routes
refuse a role without the permission and allow one with it. The role now comes
from the signed-in account behind a bearer token, so every call signs in first
and the old ``X-User-Role`` header is checked to be inert.
"""
import io

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.app.core.security import (
    ROLE_PERMISSIONS,
    Role,
    parse_role,
    permissions_for,
    required_permission,
)
from backend.app.main import app

HEADER = "X-User-Role"


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture()
def viewer_headers(demo_headers) -> dict:
    return demo_headers["Viewer"]


@pytest.fixture()
def analyst_headers(demo_headers) -> dict:
    return demo_headers["Business Analyst"]


@pytest.fixture()
def csv_bytes() -> bytes:
    buffer = io.BytesIO()
    pd.DataFrame({"Region": ["North", "South"], "Sales": [10.0, 20.0]}).to_csv(buffer, index=False)
    return buffer.getvalue()


def test_roles_endpoint_lists_all_four_roles(client):
    payload = client.get("/api/auth/roles").json()
    roles = {item["role"]: item["permissions"] for item in payload["roles"]}
    assert set(roles) == {"Admin", "Business Analyst", "Manager", "Viewer"}
    assert "settings:view" in roles["Admin"]
    assert "ai:use" not in roles["Viewer"]


def test_me_returns_the_signed_in_role_and_permissions(client, viewer_headers):
    payload = client.get("/api/auth/me", headers=viewer_headers).json()
    assert payload["role"] == "Viewer"
    assert payload["user"]["username"] == "viewer"
    assert payload["permissions"] == permissions_for(Role.VIEWER)


def test_protected_route_without_a_token_is_refused(client):
    response = client.get("/api/settings/status")
    assert response.status_code == 401
    assert response.headers["www-authenticate"] == "Bearer"
    assert "Authentication required" in response.json()["detail"]


def test_role_header_no_longer_grants_a_role(client):
    """The old demo header cannot set a role any more."""
    response = client.get("/api/settings/status", headers={HEADER: "Admin"})
    assert response.status_code == 401
    assert "X-User-Role" in response.json()["detail"]


def test_unknown_role_is_rejected():
    with pytest.raises(Exception) as error:
        parse_role("Superuser")
    assert "Superuser" in str(error.value)


def test_admin_holds_every_permission():
    assert ROLE_PERMISSIONS[Role.ADMIN] == set().union(*ROLE_PERMISSIONS.values())
    assert "ml:run" not in ROLE_PERMISSIONS[Role.VIEWER]
    assert "report:export" not in ROLE_PERMISSIONS[Role.VIEWER]
    assert "ai:use" not in ROLE_PERMISSIONS[Role.MANAGER]


def test_viewer_cannot_use_the_ai_agent(client, csv_bytes, viewer_headers):
    response = client.post(
        "/api/agent/chat",
        files={"file": ("data.csv", csv_bytes, "text/csv")},
        data={"question": "Which region sold most?"},
        headers=viewer_headers,
    )
    assert response.status_code == 403
    assert "ai:use" in response.json()["detail"]


def test_business_analyst_passes_the_agent_permission_gate(client, csv_bytes, analyst_headers):
    response = client.post(
        "/api/agent/chat",
        files={"file": ("data.csv", csv_bytes, "text/csv")},
        data={"question": "Which region sold most?"},
        headers=analyst_headers,
    )
    assert response.status_code != 403


def test_viewer_cannot_train_a_model(client, viewer_headers):
    response = client.post(
        "/api/ml/train", json={"task": "regression"}, headers=viewer_headers
    )
    assert response.status_code == 403


def test_settings_need_settings_view(client, viewer_headers, admin_headers):
    assert client.get("/api/settings/status", headers=viewer_headers).status_code == 403
    allowed = client.get("/api/settings/status", headers=admin_headers)
    assert allowed.status_code == 200
    body = allowed.json()
    assert body["llm"]["provider"]
    assert len(body["domains"]) == 4
    assert "roles" in body


def test_public_routes_stay_open(client):
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/agent/status").status_code == 200
    assert client.get("/api/auth/roles").status_code == 200


def test_route_permission_matching_prefers_the_longest_prefix():
    assert required_permission("/api/reports/export.csv") == "report:export"
    assert required_permission("/api/reports/build") == "report:read"
    assert required_permission("/api/intelligence/anomalies") == "ai:use"
    assert required_permission("/api/intelligence/status") is None
    assert required_permission("/api/health") is None
