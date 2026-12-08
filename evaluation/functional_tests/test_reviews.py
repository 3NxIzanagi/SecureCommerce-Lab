"""Product review functional regression tests."""

import secrets
import sqlite3
from contextlib import closing
from datetime import datetime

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
def review_app(request, tmp_path):
    """Create isolated synthetic review data."""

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
                "testcustomer",
                generate_password_hash("Synthetic-Test-Password!"),
                "testcustomer@example.test",
                "2026-12-01T00:00:00Z",
            ),
        )

        db.execute(
            """
            INSERT INTO products (
                id, name, description,
                price_vnd, category
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                1,
                "Wireless Mouse",
                "Compact pointing device",
                250000,
                "Peripherals",
            ),
        )

        db.execute(
            """
            INSERT INTO reviews (
                user_id, product_id, rating,
                content, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                1,
                1,
                5,
                "Existing synthetic review.",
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


def authenticated_client(app):
    """Establish a synthetic test session."""

    client = app.test_client()

    with client.session_transaction() as state:
        state["user_id"] = 1

    return client


def fetch_reviews(app):
    """Inspect stored review data independently."""

    with closing(sqlite3.connect(app.config["DATABASE_PATH"])) as db:
        db.row_factory = sqlite3.Row

        return db.execute("SELECT * FROM reviews ORDER BY id").fetchall()


def test_public_review_display(review_app):
    """REV-01: Guests can view stored reviews."""

    response = review_app.test_client().get("/products/1")

    assert response.status_code == 200
    assert b"Existing synthetic review." in response.data
    assert b"testcustomer" in response.data


def test_valid_review_submission(review_app):
    """REV-02: Valid review is persisted and displayed."""

    client = authenticated_client(review_app)

    response = client.post(
        "/products/1/reviews",
        data={
            "rating": "4",
            "content": "Useful computer accessory.",
            "user_id": "999",
            "created_at": "2000-01-01T00:00:00Z",
        },
    )

    assert response.status_code == 303
    assert response.headers["Location"] == "/products/1"

    records = fetch_reviews(review_app)

    assert len(records) == 2
    assert records[-1]["user_id"] == 1
    assert records[-1]["product_id"] == 1
    assert records[-1]["rating"] == 4
    assert records[-1]["content"] == "Useful computer accessory."

    timestamp = datetime.fromisoformat(records[-1]["created_at"])

    assert timestamp.tzinfo is not None
    assert timestamp.year != 2000

    response = client.get("/products/1")

    assert b"Useful computer accessory." in response.data


def test_anonymous_submission(review_app):
    """REV-03: Anonymous review submission is rejected."""

    client = review_app.test_client()

    response = client.post(
        "/products/1/reviews",
        data={"rating": "5", "content": "Test review"},
    )

    assert response.status_code == 303
    assert response.headers["Location"] == "/login"
    assert len(fetch_reviews(review_app)) == 1


def test_invalid_rating(review_app):
    """REV-04: Rating must be an integer from one to five."""

    client = authenticated_client(review_app)

    for rating in ("0", "6", "1.5", "invalid", ""):
        response = client.post(
            "/products/1/reviews",
            data={"rating": rating, "content": "Test"},
        )

        assert response.status_code == 400

    assert len(fetch_reviews(review_app)) == 1


def test_invalid_content(review_app):
    """REV-05: Empty and excessive content is rejected."""

    client = authenticated_client(review_app)

    for content in ("", "   ", "x" * 2001):
        response = client.post(
            "/products/1/reviews",
            data={"rating": "5", "content": content},
        )

        assert response.status_code == 400

    assert len(fetch_reviews(review_app)) == 1


def test_missing_product(review_app):
    """REV-06: Reviews require an existing product."""

    client = authenticated_client(review_app)

    response = client.post(
        "/products/99999/reviews",
        data={"rating": "5", "content": "Test review"},
    )

    assert response.status_code == 404
    assert len(fetch_reviews(review_app)) == 1


def test_review_length_boundary(review_app):
    """REV-07: Valid minimum and maximum lengths work."""

    client = authenticated_client(review_app)

    for content in ("x", "x" * 2000):
        response = client.post(
            "/products/1/reviews",
            data={"rating": "5", "content": content},
        )

        assert response.status_code == 303

    assert len(fetch_reviews(review_app)) == 3


def test_review_rendering(review_app):
    """REV-08: Characterise variant-specific review rendering."""

    client = authenticated_client(review_app)
    content = "<strong>SCL review marker</strong>"

    response = client.post(
        "/products/1/reviews",
        data={"rating": "5", "content": content},
    )

    assert response.status_code == 303
    assert fetch_reviews(review_app)[-1]["content"] == content

    variant = review_app.config["APP_VARIANT"]
    assert variant in {"vulnerable", "secured"}

    raw = content.encode()
    escaped = b"&lt;strong&gt;SCL review marker&lt;/strong&gt;"

    guest = review_app.test_client()

    for viewer in (client, guest):
        response = viewer.get("/products/1")

        assert response.status_code == 200

        if variant == "vulnerable":
            assert raw in response.data
            assert escaped not in response.data
        else:
            assert escaped in response.data
            assert raw not in response.data
