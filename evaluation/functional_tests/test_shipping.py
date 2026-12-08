"""Shipment tracking and ownership regression tests."""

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
def shipping_app(request, tmp_path):
    """Create independent synthetic shipment records."""

    variant = request.param
    path = tmp_path / f"{variant}.db"

    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA_PATH.read_text())

        password_hash = generate_password_hash("Synthetic-Test-Password!")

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
                    password_hash,
                    "one@example.test",
                    "2026-12-01T00:00:00Z",
                ),
                (
                    2,
                    "customertwo",
                    password_hash,
                    "two@example.test",
                    "2026-12-01T00:00:00Z",
                ),
            ],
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

        db.executemany(
            """
            INSERT INTO orders (
                id, user_id, product_id,
                quantity, unit_price_vnd,
                status, created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    1001,
                    1,
                    1,
                    2,
                    250000,
                    "shipped",
                    "2026-12-01T00:00:00Z",
                ),
                (
                    1002,
                    2,
                    1,
                    1,
                    250000,
                    "placed",
                    "2026-12-01T00:00:00Z",
                ),
            ],
        )

        db.executemany(
            """
            INSERT INTO shipments (
                order_id, tracking_code, status
            )
            VALUES (?, ?, ?)
            """,
            [
                (1001, "SCL-1001", "in_transit"),
                (1002, "SCL-1002", "pending"),
            ],
        )

        db.commit()

    return FACTORIES[variant](
        {
            "TESTING": True,
            "SECRET_KEY": secrets.token_hex(32),
            "DATABASE_PATH": path,
        }
    )


def customer_client(app, customer_id=1):
    """Establish an isolated synthetic customer session."""

    client = app.test_client()

    with client.session_transaction() as state:
        state["user_id"] = customer_id

    return client


def lookup(client, tracking_code):
    """Request a shipment using its tracking identifier."""

    return client.get(
        "/shipping",
        query_string={"tracking_code": tracking_code},
    )


def database_state(app):
    """Inspect order and shipment state independently."""

    with closing(sqlite3.connect(app.config["DATABASE_PATH"])) as db:
        return (
            db.execute("SELECT * FROM orders ORDER BY id").fetchall(),
            db.execute("SELECT * FROM shipments ORDER BY id").fetchall(),
        )


def test_anonymous_shipping_access(shipping_app):
    """SHP-01: Shipping lookup requires authentication."""

    client = shipping_app.test_client()

    response = lookup(client, "SCL-1001")

    assert response.status_code == 303
    assert response.headers["Location"] == "/login"


def test_shipping_form(shipping_app):
    """SHP-02: Omitted tracking code displays the form."""

    client = customer_client(shipping_app)

    response = client.get("/shipping")

    assert response.status_code == 200
    assert b"Track your shipment" in response.data
    assert b"data-tracking-code=" not in response.data


def test_owned_shipment(shipping_app):
    """SHP-03: Customers can retrieve their shipments."""

    client = customer_client(shipping_app)

    response = lookup(client, "SCL-1001")

    assert response.status_code == 200
    assert b'data-tracking-code="SCL-1001"' in response.data
    assert b"Wireless Mouse" in response.data
    assert b"in_transit" in response.data
    assert "no-store" in response.headers["Cache-Control"]


def test_unowned_shipment(shipping_app):
    """SHP-04: Another customer's shipment is denied."""

    for user_id, tracking_code in (
        (1, "SCL-1002"),
        (2, "SCL-1001"),
    ):
        client = customer_client(shipping_app, user_id)

        response = lookup(client, tracking_code)

        assert response.status_code == 404
        assert tracking_code.encode() not in response.data


def test_nonexistent_shipment(shipping_app):
    """SHP-05: Unknown tracking codes return HTTP 404."""

    client = customer_client(shipping_app)

    assert lookup(client, "SCL-99999").status_code == 404


def test_invalid_tracking_format(shipping_app):
    """SHP-06: Malformed tracking codes are rejected."""

    client = customer_client(shipping_app)

    for value in (
        "",
        "1001",
        "SCL-",
        "scl-1001",
        "SCL-abc",
        "SCL-1001 extra",
    ):
        response = lookup(client, value)

        assert response.status_code == 400


def test_tracking_length_boundaries(shipping_app):
    """SHP-07: Tracking identifiers respect length limits."""

    client = customer_client(shipping_app)

    valid_length = "SCL-" + "9" * 28
    invalid_length = "SCL-" + "9" * 29

    assert len(valid_length) == 32
    assert len(invalid_length) == 33

    assert lookup(client, valid_length).status_code == 404

    assert lookup(client, invalid_length).status_code == 400


def test_shipping_requires_get(shipping_app):
    """SHP-08: Shipment tracking is a read-only endpoint."""

    client = customer_client(shipping_app)

    response = client.post(
        "/shipping",
        data={"tracking_code": "SCL-1001"},
    )

    assert response.status_code == 405


def test_shipping_preserves_database(shipping_app):
    """SHP-09: Lookup requests do not change business data."""

    client = customer_client(shipping_app)

    before = database_state(shipping_app)

    assert lookup(client, "SCL-1001").status_code == 200
    assert lookup(client, "SCL-1002").status_code == 404
    assert lookup(client, "invalid").status_code == 400

    assert database_state(shipping_app) == before


def test_new_order_shipment_integration(shipping_app):
    """SHP-10: New orders produce accessible shipments."""

    client = customer_client(shipping_app)

    response = client.post(
        "/orders",
        data={
            "product_id": "1",
            "quantity": "2",
        },
    )

    assert response.status_code == 303

    order_id = int(response.headers["Location"].rsplit("/", 1)[-1])

    tracking_code = f"SCL-{order_id}"

    response = lookup(client, tracking_code)

    assert response.status_code == 200

    marker = f'data-tracking-code="{tracking_code}"'

    assert marker.encode() in response.data
    assert b"pending" in response.data


def test_bounded_command_interpretation(shipping_app):
    """SHP-11: Characterise bounded command interpretation."""

    client = customer_client(shipping_app)
    before = database_state(shipping_app)

    variant = shipping_app.config["APP_VARIANT"]
    assert variant in {"vulnerable", "secured"}

    header = "X-SCL-Simulated-Command"

    legitimate = lookup(client, "SCL-1001")

    assert legitimate.status_code == 200
    assert header not in legitimate.headers

    response = lookup(client, "SCL-1001;SCL_MARKER")

    if variant == "vulnerable":
        assert response.status_code == 200
        assert response.headers.get(header) == "SCL_V03_MARKER"
    else:
        assert response.status_code == 400
        assert header not in response.headers

    unowned = lookup(client, "SCL-1002;SCL_MARKER")

    expected = 404 if variant == "vulnerable" else 400

    assert unowned.status_code == expected
    assert header not in unowned.headers

    unknown = lookup(client, "SCL-99999;SCL_MARKER")

    assert unknown.status_code == expected
    assert header not in unknown.headers

    invalid = lookup(client, "SCL-1001;OTHER")

    assert invalid.status_code == 400
    assert header not in invalid.headers

    assert database_state(shipping_app) == before
