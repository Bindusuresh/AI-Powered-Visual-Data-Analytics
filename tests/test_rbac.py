"""Role-based access control tests (Member 2).

The API enforces the four roles the React client uses. These tests pin the
role catalogue, the permission each role carries, and that protected routes
refuse a role without the permission and allow one with it.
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


def test_me_returns_the_header_role_and_permissions(client):
    payload = client.get("/api/auth/me", headers={HEADER: "Viewer"}).json()
    assert payload["role"] == "Viewer"
    assert payload["permissions"] == permissions_for(Role.VIEWER)


def test_unknown_role_is_rejected(client):
    response = client.get("/api/auth/me", headers={HEADER: "Superuser"})
    assert response.status_code == 400
    assert "Superuser" in response.json()["detail"]


def test_missing_header_falls_back_to_the_default_role(client):
    payload = client.get("/api/auth/me").json()
    assert payload["role"] == parse_role(None).value


def test_admin_holds_every_permission():
    assert ROLE_PERMISSIONS[Role.ADMIN] == set().union(*ROLE_PERMISSIONS.values())
    assert "ml:run" not in ROLE_PERMISSIONS[Role.VIEWER]
    assert "report:export" not in ROLE_PERMISSIONS[Role.VIEWER]
    assert "ai:use" not in ROLE_PERMISSIONS[Role.MANAGER]


def test_viewer_cannot_use_the_ai_agent(client, csv_bytes):
    response = client.post(
        "/api/agent/chat",
        files={"file": ("data.csv", csv_bytes, "text/csv")},
        data={"question": "Which region sold most?"},
        headers={HEADER: "Viewer"},
    )
    assert response.status_code == 403
    assert "ai:use" in response.json()["detail"]


def test_business_analyst_passes_the_agent_permission_gate(client, csv_bytes):
    response = client.post(
        "/api/agent/chat",
        files={"file": ("data.csv", csv_bytes, "text/csv")},
        data={"question": "Which region sold most?"},
        headers={HEADER: "Business Analyst"},
    )
    assert response.status_code != 403


def test_viewer_cannot_train_a_model(client):
    response = client.post("/api/ml/train", json={"task": "regression"}, headers={HEADER: "Viewer"})
    assert response.status_code == 403


def test_settings_need_settings_view(client):
    assert client.get("/api/settings/status", headers={HEADER: "Viewer"}).status_code == 403
    allowed = client.get("/api/settings/status", headers={HEADER: "Admin"})
    assert allowed.status_code == 200
    body = allowed.json()
    assert body["llm"]["provider"]
    assert len(body["domains"]) == 4
    assert "roles" in body


def test_public_routes_stay_open(client):
    assert client.get("/api/health").status_code == 200
    assert client.get("/api/agent/status").status_code == 200


def test_route_permission_matching_prefers_the_longest_prefix():
    assert required_permission("/api/reports/export.csv") == "report:export"
    assert required_permission("/api/reports/build") == "report:read"
    assert required_permission("/api/intelligence/anomalies") == "ai:use"
    assert required_permission("/api/intelligence/status") is None
    assert required_permission("/api/health") is None
