"""Browser security control verification for SC-05 and SC-06."""

import secrets
import sqlite3
from contextlib import closing
from http.cookies import SimpleCookie

import pytest
from werkzeug.security import generate_password_hash

from apps.common.config import build_config
from apps.common.database import SCHEMA_PATH
from apps.secured import create_app

USERNAME = "browsercustomer"
PASSWORD = "Synthetic-Browser-Test!"

EXPECTED_CSP = {
    "default-src": "'self'",
    "script-src": "'self'",
    "style-src": "'self'",
    "img-src": "'self'",
    "object-src": "'none'",
    "base-uri": "'none'",
    "frame-ancestors": "'none'",
    "form-action": "'self'",
}


@pytest.fixture
def browser_app(tmp_path):
    """Create a secured application with isolated synthetic data."""

    path = tmp_path / "browser_security.db"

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
                "browsercustomer@example.test",
                "2026-12-01T00:00:00Z",
            ),
        )

        db.commit()

    return create_app(
        {
            "TESTING": True,
            "SECRET_KEY": secrets.token_hex(32),
            "DATABASE_PATH": path,
        }
    )


def sign_in(client):
    """Authenticate the known synthetic customer."""

    return client.post(
        "/login",
        data={
            "username": USERNAME,
            "password": PASSWORD,
        },
    )


@pytest.mark.parametrize("route", ["/", "/login", "/health"])
def test_csp_header_present(browser_app, route):
    """BRS-01: Representative responses include a CSP header."""

    response = browser_app.test_client().get(route)

    assert response.status_code == 200
    assert "Content-Security-Policy" in response.headers


def test_csp_directives(browser_app):
    """BRS-02: The configured CSP matches the expected policy."""

    response = browser_app.test_client().get("/")

    headers = response.headers.getlist("Content-Security-Policy")

    assert len(headers) == 1

    directives = [item.strip() for item in headers[0].split(";") if item.strip()]

    actual = dict(directive.split(None, 1) for directive in directives)

    assert len(directives) == len(EXPECTED_CSP)
    assert actual == EXPECTED_CSP


@pytest.mark.parametrize(
    ("route", "expected_status"),
    [
        ("/missing-browser-security-page", 404),
        ("/health", 503),
    ],
)
def test_csp_error_responses(browser_app, tmp_path, route, expected_status):
    """BRS-03: Representative error responses retain CSP."""

    if expected_status == 503:
        browser_app.config["DATABASE_PATH"] = tmp_path / "missing.db"

    response = browser_app.test_client().get(route)

    assert response.status_code == expected_status
    assert "Content-Security-Policy" in response.headers


def test_local_stylesheet(browser_app):
    """BRS-04: Legitimate local CSS remains available."""

    client = browser_app.test_client()

    home = client.get("/")

    assert home.status_code == 200
    assert b"/static/css/foundation.css" in home.data

    response = client.get("/static/css/foundation.css")

    assert response.status_code == 200
    assert response.mimetype == "text/css"

    response.close()


def test_httponly_configuration(browser_app):
    """BRS-05: HttpOnly is an explicit security policy."""

    assert build_config("secured")["SESSION_COOKIE_HTTPONLY"] is True
    assert build_config("vulnerable")["SESSION_COOKIE_HTTPONLY"] is True
    assert browser_app.config["SESSION_COOKIE_HTTPONLY"] is True


def test_httponly_session_cookie(browser_app):
    """BRS-06: The issued session cookie includes HttpOnly."""

    client = browser_app.test_client()
    response = sign_in(client)

    assert response.status_code == 303

    cookies = SimpleCookie()

    for header in response.headers.getlist("Set-Cookie"):
        cookies.load(header)

    name = browser_app.config["SESSION_COOKIE_NAME"]

    assert name in cookies
    assert cookies[name]["httponly"]


def test_legitimate_session_preserved(browser_app):
    """BRS-07: Legitimate authentication remains functional."""

    client = browser_app.test_client()

    response = sign_in(client)

    assert response.status_code == 303

    with client.session_transaction() as state:
        assert state["user_id"] == 1
        assert "password" not in state
        assert "password_hash" not in state

    home = client.get("/")

    assert home.status_code == 200
    assert b"Sign out" in home.data
