"""Shared test setup: a throwaway user store and signed-in test clients.

The API authenticates every protected route, so the tests need accounts. This
module points ``INSIGHT360_DB_PATH`` at a temporary file before the app is
imported (the tests never touch ``data/insight360.db``) and exposes bearer
headers for the four seeded demo accounts, one per role.
"""
import os
import tempfile

import pytest

_TEMP_DIR = tempfile.mkdtemp(prefix="insight360-tests-")
os.environ.setdefault("INSIGHT360_DB_PATH", os.path.join(_TEMP_DIR, "insight360-test.db"))
os.environ.setdefault("INSIGHT360_SESSION_TTL_MINUTES", "480")

# Username and password of each seeded demo account, by role.
DEMO_CREDENTIALS = {
    "Admin": ("admin", "Admin@123"),
    "Business Analyst": ("analyst", "Analyst@123"),
    "Manager": ("manager", "Manager@123"),
    "Viewer": ("viewer", "Viewer@123"),
}


def bearer_headers(client, username: str, password: str) -> dict:
    """Sign in through the API and return the Authorization header."""
    response = client.post(
        "/api/auth/login", json={"username": username, "password": password}
    )
    assert response.status_code == 200, response.text
    return {"Authorization": f"Bearer {response.json()['access_token']}"}


@pytest.fixture(scope="session", autouse=True)
def user_store():
    """Make sure the schema and the demo accounts exist for this session."""
    from backend.app.database.models import init_db

    init_db()
    yield


@pytest.fixture(scope="session")
def demo_headers(user_store) -> dict:
    """Bearer headers for each demo role: {'Admin': {...}, 'Viewer': {...}}."""
    from fastapi.testclient import TestClient

    from backend.app.main import app

    client = TestClient(app)
    return {
        role: bearer_headers(client, username, password)
        for role, (username, password) in DEMO_CREDENTIALS.items()
    }


@pytest.fixture(scope="session")
def admin_headers(demo_headers) -> dict:
    """Bearer headers for the Admin demo account."""
    return demo_headers["Admin"]
