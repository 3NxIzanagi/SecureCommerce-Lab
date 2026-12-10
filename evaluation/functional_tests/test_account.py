"""Account management and CSRF regression tests."""

import re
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


@pytest.fixture(params=["vulnerable", "secured"])
def account_app(request, tmp_path):
    """Create two isolated synthetic customer records."""

    variant = request.param
    path = tmp_path / f"{variant}.db"

    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA_PATH.read_text())

        db.executemany(
            """
            INSERT INTO users (
                id, username, password_hash,
                email, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            [
                (
                    1,
                    "customerone",
                    generate_password_hash("Synthetic-Test-Password!"),
                    "one@example.test",
                    "2026-12-01T00:00:00Z",
                ),
                (
                    2,
                    "customertwo",
                    generate_password_hash("Synthetic-Test-Password!"),
                    "two@example.test",
                    "2026-12-01T00:00:00Z",
                ),
            ],
        )

        db.commit()

    return FACTORIES[variant](
        {
            "TESTING": True,
            "SERVER_NAME": "127.0.0.1:5000",
            "SECRET_KEY": secrets.token_hex(32),
            "DATABASE_PATH": path,
        }
    )


def authenticated_client(app, user_id=1):
    """Establish a synthetic customer session."""

    client = app.test_client()

    # Represent the trusted laboratory origin in test requests.
    client.environ_base["HTTP_ORIGIN"] = "http://127.0.0.1:5000"

    with client.session_transaction() as state:
        state["user_id"] = user_id

    return client


def get_token(client):
    """Read the signed token from the account form."""

    response = client.get("/account")

    assert response.status_code == 200

    match = re.search(
        rb'name="csrf_token"\s+value="([^"]+)"',
        response.data,
    )

    assert match is not None

    return match.group(1).decode()


def get_users(app):
    """Inspect customer state independently."""

    with closing(sqlite3.connect(app.config["DATABASE_PATH"])) as db:
        return db.execute("SELECT * FROM users ORDER BY id").fetchall()


def get_emails(app):
    """Return current email addresses."""

    with closing(sqlite3.connect(app.config["DATABASE_PATH"])) as db:
        return dict(db.execute("SELECT id, email FROM users ORDER BY id").fetchall())


def test_anonymous_account_access(account_app):
    """ACC-01: Account operations require authentication."""

    client = account_app.test_client()

    before = get_users(account_app)

    for response in (
        client.get("/account"),
        client.post(
            "/account",
            data={"email": "changed@example.test"},
        ),
    ):
        assert response.status_code == 303
        assert response.headers["Location"] == "/login"

    assert get_users(account_app) == before


def test_account_display(account_app):
    """ACC-02: Display only the current customer's account."""

    client = authenticated_client(account_app)

    response = client.get("/account")

    assert response.status_code == 200
    assert b"customerone" in response.data
    assert b"one@example.test" in response.data

    assert b"customertwo" not in response.data
    assert b"two@example.test" not in response.data

    assert "no-store" in response.headers["Cache-Control"]

    get_token(client)


def test_valid_email_update(account_app):
    """ACC-03: Update the session-derived customer only."""

    client = authenticated_client(account_app)

    before = get_users(account_app)

    response = client.post(
        "/account",
        data={
            "email": "updated@example.test",
            "csrf_token": get_token(client),
            "user_id": "2",
            "username": "customertwo",
        },
    )

    assert response.status_code == 303
    assert response.headers["Location"] == "/account"

    assert get_emails(account_app) == {
        1: "updated@example.test",
        2: "two@example.test",
    }

    after = get_users(account_app)

    # Only the first customer's email may change.
    assert after[0][:3] == before[0][:3]
    assert after[0][4:] == before[0][4:]
    assert after[1] == before[1]

    response = client.get("/account")

    assert b"updated@example.test" in response.data


def test_invalid_email(account_app):
    """ACC-04: Invalid emails cannot modify customer data."""

    client = authenticated_client(account_app)
    token = get_token(client)

    before = get_users(account_app)

    for email in (
        "",
        "invalid-email",
        "@example.test",
        "customer@",
        "a..b@example.test",
        "customer@-example.test",
        "customer@example..test",
        "customer @example.test",
        "a" * 65 + "@example.test",
        "a" * 255 + "@example.test",
    ):
        response = client.post(
            "/account",
            data={
                "email": email,
                "csrf_token": token,
            },
        )

        assert response.status_code == 400

    assert get_users(account_app) == before


def test_duplicate_email(account_app):
    """ACC-05: Duplicate addresses return HTTP 409."""

    client = authenticated_client(account_app)
    token = get_token(client)

    before = get_users(account_app)

    for email in (
        "two@example.test",
        "TWO@EXAMPLE.TEST",
    ):
        response = client.post(
            "/account",
            data={
                "email": email,
                "csrf_token": token,
            },
        )

        assert response.status_code == 409

    assert get_users(account_app) == before


def test_same_email_update(account_app):
    """ACC-06: Keeping the current email is permitted."""

    client = authenticated_client(account_app)

    before = get_users(account_app)

    response = client.post(
        "/account",
        data={
            "email": "one@example.test",
            "csrf_token": get_token(client),
        },
    )

    assert response.status_code == 303
    assert get_users(account_app) == before


def assert_csrf_policy_result(app, response, before):
    """Verify variant-specific behavior and independent customer state."""

    variant = app.config["APP_VARIANT"]

    assert variant in ("vulnerable", "secured")
    assert [row[0] for row in before] == [1, 2]
    assert before[0][3] == "one@example.test"

    if variant == "secured":
        assert response.status_code == 400
        assert get_users(app) == before
        return

    assert response.status_code == 303
    assert response.headers["Location"] == "/account"

    expected = [
        (
            *before[0][:3],
            "changed@example.test",
            *before[0][4:],
        ),
        before[1],
    ]

    assert get_users(app) == expected


def test_missing_csrf_token(account_app):
    """ACC-07: Characterize missing-token policy behavior."""

    client = authenticated_client(account_app)

    before = get_users(account_app)

    response = client.post(
        "/account",
        data={"email": "changed@example.test"},
    )

    assert_csrf_policy_result(account_app, response, before)


def test_invalid_csrf_token(account_app):
    """ACC-08: Characterize invalid-token policy behavior."""

    client = authenticated_client(account_app)

    get_token(client)

    before = get_users(account_app)

    response = client.post(
        "/account",
        data={
            "email": "changed@example.test",
            "csrf_token": "invalid-test-token",
        },
    )

    assert_csrf_policy_result(account_app, response, before)


def test_cross_session_token(account_app):
    """ACC-09: Characterize cross-session token behavior."""

    first_client = authenticated_client(account_app)
    second_client = authenticated_client(account_app)

    first_token = get_token(first_client)
    second_token = get_token(second_client)

    assert first_token != second_token

    before = get_users(account_app)

    response = first_client.post(
        "/account",
        data={
            "email": "changed@example.test",
            "csrf_token": second_token,
        },
    )

    assert_csrf_policy_result(account_app, response, before)


def test_read_operations_preserve_state(account_app):
    """ACC-10: GET requests do not modify customer records."""

    client = authenticated_client(account_app)

    before = get_users(account_app)

    response = client.get(
        "/account",
        query_string={"email": "changed@example.test"},
    )

    assert response.status_code == 200
    assert get_users(account_app) == before
