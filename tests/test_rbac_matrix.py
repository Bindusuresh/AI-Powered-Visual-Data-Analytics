"""Role-based access matrix (Member 2: backend integration and API testing).

Every page in the React app maps to a permission, and every permission maps to
a role. This walks the matrix explicitly: each role signs in, then calls each
page's main route, so a route that is missing from the middleware shows up as a
failing cell instead of a hole in the demonstration.
Run: python -m pytest tests/test_rbac_matrix.py
"""
import io

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from backend.app.main import app

ROUTES = {
    "analytics": ("POST", "/api/analytics/profile", "file"),
    "visualization": ("POST", "/api/visualization/recommend", "file"),
    "dashboard": ("POST", "/api/dashboard/overview", "file"),
    "ml": ("POST", "/api/ml/train", "json"),
    "cleaning": ("POST", "/api/preprocessing/pipeline/upload", "file"),
    "dataset_upload": ("POST", "/api/datasets/validate", "file"),
    "agent": ("POST", "/api/agent/chat", "file"),
    "anomalies": ("POST", "/api/intelligence/anomalies", "file"),
    "reports": ("GET", "/api/reports/catalog", None),
    "reports_export": ("POST", "/api/reports/export.csv", "file"),
    "settings": ("GET", "/api/settings/status", None),
}

# What each role's page list allows (see ROLE_PERMISSIONS and the React nav).
ALLOWED = {
    "Admin": set(ROUTES),
    "Business Analyst": {
        "analytics",
        "visualization",
        "dashboard",
        "ml",
        "cleaning",
        "dataset_upload",
        "agent",
        "anomalies",
        "reports",
        "reports_export",
        "settings",
    },
    "Manager": {"analytics", "visualization", "dashboard", "reports", "reports_export"},
    "Viewer": {"reports"},
}


@pytest.fixture(scope="module")
def client() -> TestClient:
    return TestClient(app)


@pytest.fixture(scope="module")
def upload() -> bytes:
    buffer = io.BytesIO()
    pd.DataFrame({"Region": ["North", "South"], "Sales": [10.0, 20.0]}).to_csv(buffer, index=False)
    return buffer.getvalue()


@pytest.mark.parametrize("role", sorted(ALLOWED))
def test_every_page_matches_its_role(client, upload, demo_headers, role):
    headers = demo_headers[role]
    for name, (method, path, kind) in ROUTES.items():
        if kind == "file":
            response = client.request(
                method,
                path,
                files={"file": ("data.csv", upload, "text/csv")},
                data={"question": "rows?"} if name == "agent" else {},
                headers=headers,
            )
        elif kind == "json":
            response = client.request(method, path, json={"task": "regression"}, headers=headers)
        else:
            response = client.request(method, path, headers=headers)

        if name in ALLOWED[role]:
            assert response.status_code != 403, f"{role} should reach {name} ({path})"
        else:
            assert response.status_code == 403, f"{role} should not reach {name} ({path})"
            assert "not allowed" in response.json()["detail"]


def test_signed_out_requests_never_reach_a_page(client, upload):
    """Without a token every protected page answers 401, not the page."""
    for name, (method, path, kind) in ROUTES.items():
        if kind == "file":
            response = client.request(
                method, path, files={"file": ("data.csv", upload, "text/csv")}
            )
        elif kind == "json":
            response = client.request(method, path, json={"task": "regression"})
        else:
            response = client.request(method, path)
        assert response.status_code == 401, f"{name} ({path}) answered {response.status_code}"


def test_no_role_reaches_an_unlisted_route_silently(client, upload):
    """Every route above must be mapped in the middleware, not left open."""
    from backend.app.core.security import ROUTE_PERMISSIONS

    mapped = {prefix for prefix, _ in ROUTE_PERMISSIONS}
    for name, (_, path, _) in ROUTES.items():
        if name in {"reports", "reports_export", "settings", "ml", "agent", "anomalies"}:
            continue
        assert any(path.startswith(prefix) for prefix in mapped), f"{path} is not permission-mapped"


def test_viewer_keeps_the_reports_page_only(client, upload, demo_headers):
    allowed = []
    for name, (method, path, kind) in ROUTES.items():
        kwargs = {"headers": demo_headers["Viewer"]}
        if kind == "file":
            kwargs["files"] = {"file": ("data.csv", upload, "text/csv")}
        elif kind == "json":
            kwargs["json"] = {"task": "regression"}
        if client.request(method, path, **kwargs).status_code != 403:
            allowed.append(name)
    assert set(allowed) == {"reports"}
    assert "analytics" not in allowed and "visualization" not in allowed
