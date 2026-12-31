"""Login, session and password tests (Member 2: real authentication).

Covers what the login system has to get right: the seeded demo accounts sign in
with the documented passwords, a wrong password and an unknown username are
refused the same way, a token decides the role, signing out or expiring a token
invalidates it, a password change retires the old password and the account's
other sessions, and the stored passwords are argon2 hashes rather than the
passwords themselves.
"""
from datetime import timedelta

import pytest
from fastapi.testclient import TestClient

from backend.app.database.connection import connect
from backend.app.main import app
from backend.app.services import user_store

DEMO_ACCOUNTS = {
    "admin": ("Admin", "Admin@123"),
    "analyst": ("Business Analyst", "Analyst@123"),
    "manager": ("Manager", "Manager@123"),
    "viewer": ("Viewer", "Viewer@123"),
}


@pytest.fixture()
def client() -> TestClient:
    return TestClient(app)


def sign_in(client, username, password):
    return client.post(
        "/api/auth/login", json={"username": username, "password": password}
    )


def auth(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.mark.parametrize("username", sorted(DEMO_ACCOUNTS))
def test_each_demo_account_signs_in_with_its_role(client, username):
    role, password = DEMO_ACCOUNTS[username]
    response = sign_in(client, username, password)
    assert response.status_code == 200, response.text
    body = response.json()
    assert body["token_type"] == "bearer"
    assert body["access_token"]
    assert body["user"]["role"] == role
    assert body["user"]["username"] == username
    assert body["user"]["permissions"]

    me = client.get("/api/auth/me", headers=auth(body["access_token"]))
    assert me.status_code == 200
    assert me.json()["role"] == role


def test_wrong_password_is_refused(client):
    response = sign_in(client, "admin", "not-the-password")
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password."
    assert "access_token" not in response.json()


def test_unknown_username_is_refused_the_same_way(client):
    response = sign_in(client, "nobody", "whatever")
    assert response.status_code == 401
    assert response.json()["detail"] == "Incorrect username or password."


def test_missing_username_or_password_is_a_validation_error(client):
    assert client.post("/api/auth/login", json={"username": "admin"}).status_code == 422
    assert client.post("/api/auth/login", json={"username": "", "password": ""}).status_code == 422


def test_an_invalid_token_is_refused(client):
    for header in (auth("not-a-real-token"), auth("x" * 43)):
        response = client.get("/api/auth/me", headers=header)
        assert response.status_code == 401
        assert "invalid or has expired" in response.json()["detail"]


def test_a_request_without_a_usable_token_asks_for_one(client):
    for header in ({}, {"Authorization": "Bearer "}, {"Authorization": "Basic abc"}):
        response = client.get("/api/auth/me", headers=header)
        assert response.status_code == 401
        assert "Authentication required" in response.json()["detail"]


def test_an_expired_token_is_refused(client):
    user = user_store.get_user_by_username("viewer")
    expired = user_store.create_session(user, ttl=timedelta(seconds=-5))
    response = client.get("/api/auth/me", headers=auth(expired.token))
    assert response.status_code == 401
    assert "invalid or has expired" in response.json()["detail"]


def test_logout_invalidates_the_token(client):
    token = sign_in(client, "viewer", "Viewer@123").json()["access_token"]
    assert client.get("/api/auth/me", headers=auth(token)).status_code == 200

    logout = client.post("/api/auth/logout", headers=auth(token))
    assert logout.status_code == 200
    assert logout.json()["revoked"] is True

    assert client.get("/api/auth/me", headers=auth(token)).status_code == 401
    assert client.get("/api/reports/catalog", headers=auth(token)).status_code == 401


def test_logout_without_a_token_is_harmless(client):
    response = client.post("/api/auth/logout")
    assert response.status_code == 200
    assert response.json()["revoked"] is False


@pytest.mark.parametrize(
    "role, method, path, payload",
    [
        ("Viewer", "GET", "/api/settings/status", {}),
        ("Viewer", "POST", "/api/ml/train", {"json": {"task": "regression"}}),
        ("Viewer", "POST", "/api/analytics/profile", {"files": {"file": ("d.csv", b"a,b\n1,2\n", "text/csv")}}),
        ("Manager", "POST", "/api/agent/chat", {"files": {"file": ("d.csv", b"a,b\n1,2\n", "text/csv")}}),
        ("Manager", "GET", "/api/settings/status", {}),
        ("Manager", "POST", "/api/ml/train", {"json": {"task": "regression"}}),
    ],
)
def test_each_role_is_blocked_from_a_route_it_may_not_use(
    client, demo_headers, role, method, path, payload
):
    response = client.request(method, path, headers=demo_headers[role], **payload)
    assert response.status_code == 403, response.text
    assert "not allowed" in response.json()["detail"]


def test_passwords_are_stored_as_argon2_hashes(client):
    with connect() as connection:
        rows = connection.execute("SELECT username, password_hash FROM users").fetchall()
    assert rows
    for row in rows:
        stored = row["password_hash"]
        assert stored.startswith("$argon2id$"), row["username"]
        assert stored != "Admin@123" and stored != "Viewer@123"


def test_password_change_retires_the_old_password_and_other_sessions(client):
    username = "pw-change-test"
    password = "FirstPass@123"
    if user_store.get_user_by_username(username) is None:
        user_store.create_user(username, password, role="Viewer", full_name="Password Test")

    first = sign_in(client, username, password)
    assert first.status_code == 200, first.text
    first_token = first.json()["access_token"]

    second_token = sign_in(client, username, password).json()["access_token"]

    changed = client.post(
        "/api/auth/password",
        json={"current_password": password, "new_password": "SecondPass@123"},
        headers=auth(first_token),
    )
    assert changed.status_code == 200
    assert changed.json()["other_sessions_signed_out"] >= 1

    # The session that changed the password keeps working; the other one does not.
    assert client.get("/api/auth/me", headers=auth(first_token)).status_code == 200
    assert client.get("/api/auth/me", headers=auth(second_token)).status_code == 401

    # The old password is retired, the new one works.
    assert sign_in(client, username, password).status_code == 401
    assert sign_in(client, username, "SecondPass@123").status_code == 200


def test_password_change_needs_the_current_password(client, demo_headers):
    token = demo_headers["Viewer"]["Authorization"].split(" ", 1)[1]
    response = client.post(
        "/api/auth/password",
        json={"current_password": "wrong-one", "new_password": "AnotherPass@123"},
        headers=auth(token),
    )
    assert response.status_code == 400
    assert "current password" in response.json()["detail"].lower()


def test_password_change_rejects_a_short_or_reused_password(client, demo_headers):
    token = demo_headers["Viewer"]["Authorization"].split(" ", 1)[1]
    short = client.post(
        "/api/auth/password",
        json={"current_password": "Viewer@123", "new_password": "short"},
        headers=auth(token),
    )
    assert short.status_code == 422

    reused = client.post(
        "/api/auth/password",
        json={"current_password": "Viewer@123", "new_password": "Viewer@123"},
        headers=auth(token),
    )
    assert reused.status_code == 400
    assert "different" in reused.json()["detail"].lower()


def test_password_change_needs_a_session(client):
    response = client.post(
        "/api/auth/password",
        json={"current_password": "Viewer@123", "new_password": "AnotherPass@123"},
    )
    assert response.status_code == 401


def test_a_deactivated_account_cannot_sign_in(client):
    username = "deactivated-test"
    if user_store.get_user_by_username(username) is None:
        user_store.create_user(username, "Inactive@123", role="Viewer")
    user = user_store.get_user_by_username(username)
    user_store.set_active(user.id, False)
    try:
        assert sign_in(client, username, "Inactive@123").status_code == 401
    finally:
        user_store.set_active(user.id, True)
