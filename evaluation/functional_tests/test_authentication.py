"""Authentication and session regression tests."""

import secrets
import sqlite3
from contextlib import closing

import pytest
from werkzeug.security import generate_password_hash

from apps.common.database import SCHEMA_PATH
from apps.secured import create_app as create_secured
from apps.vulnerable import create_app as create_vulnerable

FACTORIES = {
    "vulnerable": create_vulnerable,
    "secured": create_secured,
}

USERNAME = "testcustomer"
PASSWORD = "Synthetic-Test-Password!"


@pytest.fixture(params=["vulnerable", "secured"])
def auth_app(request, tmp_path):
    """Create an isolated application and synthetic account."""

    variant = request.param
    path = tmp_path / f"{variant}.db"

    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA_PATH.read_text())

        db.execute(
            """
            INSERT INTO users (
                id, username, password_hash,
                email, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                1,
                USERNAME,
                generate_password_hash(PASSWORD),
                "testcustomer@example.test",
                "2026-12-01T00:00:00Z",
            ),
        )

        db.commit()

    return FACTORIES[variant](
        {
            "TESTING": True,
            "SECRET_KEY": secrets.token_hex(32),
            "DATABASE_PATH": path,
        }
    )


def sign_in(client):
    """Authenticate the synthetic customer."""

    return client.post(
        "/login",
        data={
            "username": USERNAME,
            "password": PASSWORD,
        },
    )


def test_login_page(auth_app):
    """AUTH-01: Login page is available."""

    response = auth_app.test_client().get("/login")

    assert response.status_code == 200
    assert b"Sign in" in response.data


def test_valid_login(auth_app):
    """AUTH-02: Valid credentials establish a session."""

    client = auth_app.test_client()
    response = sign_in(client)

    assert response.status_code == 303
    assert response.headers["Location"] == "/"

    with client.session_transaction() as state:
        assert state["user_id"] == 1
        assert "password" not in state
        assert "password_hash" not in state


def test_invalid_credentials(auth_app):
    """AUTH-03: Invalid credentials return generic errors."""

    client = auth_app.test_client()

    for username in (USERNAME, "unknownuser"):
        response = client.post(
            "/login",
            data={
                "username": username,
                "password": "incorrect-password",
            },
        )

        assert response.status_code == 401
        assert b"Invalid username or password." in response.data

    with client.session_transaction() as state:
        assert "user_id" not in state


def test_invalid_login_input(auth_app):
    """AUTH-04: Invalid inputs are rejected."""

    client = auth_app.test_client()

    cases = [
        {},
        {"username": "ab", "password": PASSWORD},
        {"username": USERNAME, "password": ""},
        {"username": USERNAME, "password": "x" * 257},
    ]

    for data in cases:
        response = client.post("/login", data=data)

        assert response.status_code == 400


def test_logout(auth_app):
    """AUTH-05: Logout clears the current session."""

    client = auth_app.test_client()

    assert sign_in(client).status_code == 303

    response = client.post("/logout")

    assert response.status_code == 303

    with client.session_transaction() as state:
        assert "user_id" not in state


def test_logout_requires_post(auth_app):
    """AUTH-06: GET cannot perform logout."""

    client = auth_app.test_client()

    assert sign_in(client).status_code == 303
    assert client.get("/logout").status_code == 405

    with client.session_transaction() as state:
        assert state["user_id"] == 1


def test_anonymous_logout(auth_app):
    """AUTH-07: Anonymous users cannot access protected views."""

    client = auth_app.test_client()
    response = client.post("/logout")

    assert response.status_code == 303
    assert response.headers["Location"] == "/login"


def test_stale_session(auth_app):
    """AUTH-08: A missing customer invalidates the session."""

    client = auth_app.test_client()

    with client.session_transaction() as state:
        state["user_id"] = 99999

    response = client.post("/logout")

    assert response.status_code == 303
    assert response.headers["Location"] == "/login"

    with client.session_transaction() as state:
        assert "user_id" not in state
