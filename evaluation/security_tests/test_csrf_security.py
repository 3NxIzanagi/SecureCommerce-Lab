"""Defensive verification for SC-11 and SC-12."""

import re
import secrets
import sqlite3
from contextlib import closing
from http.cookies import SimpleCookie

import pytest
from werkzeug.security import generate_password_hash

from apps.common.config import build_config
from apps.common.database import SCHEMA_PATH
from apps.secured import create_app

TRUSTED_ORIGIN = "http://127.0.0.1:5000"

USERNAME = "csrfcustomer"
PASSWORD = "Synthetic-CSRF-Test!"
INITIAL_EMAIL = "csrfcustomer@example.test"
UPDATED_EMAIL = "updated@example.test"


@pytest.fixture
def csrf_app(tmp_path):
    """Create an isolated secured application."""

    path = tmp_path / "csrf_security.db"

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
                INITIAL_EMAIL,
                "2026-12-01T00:00:00Z",
            ),
        )

        db.commit()

    return create_app(
        {
            "TESTING": True,
            "SECRET_KEY": secrets.token_hex(32),
            "DATABASE_PATH": path,
            "SERVER_NAME": "127.0.0.1:5000",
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


@pytest.fixture
def customer_client(csrf_app):
    """Return an authenticated synthetic test client."""

    client = csrf_app.test_client()

    response = sign_in(client)

    assert response.status_code == 303

    return client


def account_token(client):
    """Read the token from the legitimate account form."""

    response = client.get("/account")

    assert response.status_code == 200

    match = re.search(
        rb'name="csrf_token"\s+value="([^"]+)"',
        response.data,
    )

    assert match is not None

    return match.group(1).decode()


def current_email(app):
    """Independently inspect the synthetic account state."""

    with closing(sqlite3.connect(app.config["DATABASE_PATH"])) as db:
        return db.execute(
            "SELECT email FROM users WHERE id = ?",
            (1,),
        ).fetchone()[0]


def test_samesite_configuration(csrf_app):
    """CSF-01: Explicit SameSite policy is configured."""

    for variant in ("secured", "vulnerable"):
        config = build_config(variant)

        assert config["SESSION_COOKIE_SAMESITE"] == "Lax"
        assert config["SESSION_COOKIE_HTTPONLY"] is True

    assert csrf_app.config["SESSION_COOKIE_SAMESITE"] == "Lax"
    assert csrf_app.config["SESSION_COOKIE_DOMAIN"] is None


def test_session_cookie_attributes(csrf_app):
    """CSF-02: Issued cookies retain required attributes."""

    response = sign_in(csrf_app.test_client())

    assert response.status_code == 303

    cookies = SimpleCookie()

    for header in response.headers.getlist("Set-Cookie"):
        cookies.load(header)

    name = csrf_app.config["SESSION_COOKIE_NAME"]

    assert name in cookies
    assert cookies[name]["samesite"] == "Lax"
    assert cookies[name]["httponly"]
    assert not cookies[name]["domain"]


def test_trusted_origin_account_update(csrf_app, customer_client):
    """CSF-03: Legitimate account updates remain available."""

    assert current_email(csrf_app) == INITIAL_EMAIL

    response = customer_client.post(
        "/account",
        headers={"Origin": TRUSTED_ORIGIN},
        data={
            "email": UPDATED_EMAIL,
            "csrf_token": account_token(customer_client),
        },
    )

    assert response.status_code == 303
    assert response.headers["Location"] == "/account"
    assert current_email(csrf_app) == UPDATED_EMAIL


@pytest.mark.parametrize(
    "origin",
    [
        None,
        "null",
        "https://untrusted.example.test",
        "invalid-origin",
    ],
    ids=[
        "missing",
        "opaque",
        "untrusted",
        "invalid",
    ],
)
def test_origin_validation(csrf_app, customer_client, origin):
    """CSF-04: Invalid provenance cannot modify account state."""

    headers = {}

    if origin is not None:
        headers["Origin"] = origin

    before = current_email(csrf_app)

    response = customer_client.post(
        "/account",
        headers=headers,
        data={
            "email": UPDATED_EMAIL,
            "csrf_token": account_token(customer_client),
        },
    )

    assert response.status_code == 400
    assert b"Untrusted request origin." in response.data
    assert current_email(csrf_app) == before


def test_legitimate_account_read(csrf_app, customer_client):
    """CSF-05: Account reads retain their existing behaviour."""

    before = current_email(csrf_app)

    response = customer_client.get("/account")

    assert response.status_code == 200
    assert current_email(csrf_app) == before
