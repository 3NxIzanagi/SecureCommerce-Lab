"""Order management and transaction regression tests."""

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
def order_app(request, tmp_path):
    """Create two synthetic customers and their orders."""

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
                    1,
                    250000,
                    "placed",
                    "2026-12-01T00:00:00Z",
                ),
                (
                    1002,
                    2,
                    1,
                    2,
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
                (1001, "SCL-1001", "pending"),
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


def database_records(app):
    """Read transaction state independently of HTTP responses."""

    with closing(sqlite3.connect(app.config["DATABASE_PATH"])) as db:
        db.row_factory = sqlite3.Row

        orders = db.execute("SELECT * FROM orders ORDER BY id").fetchall()

        shipments = db.execute("SELECT * FROM shipments ORDER BY order_id").fetchall()

        return orders, shipments


def test_anonymous_order_access(order_app):
    """ORD-01: Order operations require authentication."""

    client = order_app.test_client()

    responses = [
        client.get("/orders"),
        client.get("/orders/1001"),
        client.post(
            "/orders",
            data={"product_id": "1", "quantity": "2"},
        ),
    ]

    for response in responses:
        assert response.status_code == 303
        assert response.headers["Location"] == "/login"

    orders, shipments = database_records(order_app)

    assert len(orders) == 2
    assert len(shipments) == 2


def test_valid_order_placement(order_app):
    """ORD-02: Order and shipment are created together."""

    client = customer_client(order_app)

    response = client.post(
        "/orders",
        data={
            "product_id": "1",
            "quantity": "3",
            "user_id": "2",
            "unit_price_vnd": "1",
            "status": "delivered",
            "tracking_code": "CLIENT-VALUE",
        },
    )

    assert response.status_code == 303

    orders, shipments = database_records(order_app)

    assert len(orders) == 3
    assert len(shipments) == 3

    order = orders[-1]
    shipment = shipments[-1]

    assert order["user_id"] == 1
    assert order["product_id"] == 1
    assert order["quantity"] == 3
    assert order["unit_price_vnd"] == 250000
    assert order["status"] == "placed"

    assert shipment["order_id"] == order["id"]
    assert shipment["tracking_code"] == f"SCL-{order['id']}"
    assert shipment["status"] == "pending"

    assert response.headers["Location"] == (f"/orders/{order['id']}")

    detail = client.get(response.headers["Location"])

    assert detail.status_code == 200
    assert b"750,000 VND" in detail.data


def test_invalid_quantity(order_app):
    """ORD-03: Reject invalid quantities."""

    client = customer_client(order_app)

    for quantity in ("", "0", "-1", "11", "1.5", "invalid"):
        response = client.post(
            "/orders",
            data={
                "product_id": "1",
                "quantity": quantity,
            },
        )

        assert response.status_code == 400

    orders, shipments = database_records(order_app)

    assert len(orders) == 2
    assert len(shipments) == 2


def test_invalid_product_identifier(order_app):
    """ORD-04: Reject malformed product identifiers."""

    client = customer_client(order_app)

    for product_id in ("", "0", "-1", "abc", "9" * 30):
        response = client.post(
            "/orders",
            data={
                "product_id": product_id,
                "quantity": "1",
            },
        )

        assert response.status_code == 400

    orders, shipments = database_records(order_app)

    assert len(orders) == 2
    assert len(shipments) == 2


def test_missing_product(order_app):
    """ORD-05: Missing products cannot be purchased."""

    client = customer_client(order_app)

    response = client.post(
        "/orders",
        data={
            "product_id": "99999",
            "quantity": "1",
        },
    )

    assert response.status_code == 404

    orders, shipments = database_records(order_app)

    assert len(orders) == 2
    assert len(shipments) == 2


def test_order_history_ownership(order_app):
    """ORD-06: History contains only customer-owned orders."""

    for customer_id, own, other in (
        (1, 1001, 1002),
        (2, 1002, 1001),
    ):
        client = customer_client(
            order_app,
            customer_id,
        )

        response = client.get("/orders")

        assert response.status_code == 200

        assert f'data-order-id="{own}"'.encode() in response.data
        assert f'data-order-id="{other}"'.encode() not in response.data


def test_owned_order_detail(order_app):
    """ORD-07: Owners can view their order details."""

    client = customer_client(order_app)

    response = client.get("/orders/1001")

    assert response.status_code == 200
    assert b"Order #1001" in response.data
    assert b"SCL-1001" in response.data


@pytest.mark.parametrize("order_app", ["secured"], indirect=True)
@pytest.mark.parametrize(
    ("customer_id", "own_id", "other_id"),
    [
        (1, 1001, 1002),
        (2, 1002, 1001),
    ],
    ids=["customer-one", "customer-two"],
)
def test_unowned_order_detail(order_app, customer_id, own_id, other_id):
    """ORD-08: Verify secured object-level authorization."""

    before = database_records(order_app)
    client = customer_client(order_app, customer_id)

    own = client.get(f"/orders/{own_id}")

    assert own.status_code == 200
    assert f"Order #{own_id}".encode() in own.data
    assert f"SCL-{own_id}".encode() in own.data

    denied = client.get(f"/orders/{other_id}")

    assert denied.status_code == 404
    assert f"Order #{other_id}".encode() not in denied.data
    assert f"SCL-{other_id}".encode() not in denied.data

    assert database_records(order_app) == before


def test_missing_order(order_app):
    """ORD-09: Missing resources return HTTP 404."""

    client = customer_client(order_app)

    for identifier in (99999, 2**63):
        response = client.get(f"/orders/{identifier}")

        assert response.status_code == 404


def test_quantity_boundaries(order_app):
    """ORD-10: Minimum and maximum quantities are valid."""

    client = customer_client(order_app)

    for quantity in ("1", "10"):
        response = client.post(
            "/orders",
            data={
                "product_id": "1",
                "quantity": quantity,
            },
        )

        assert response.status_code == 303

    orders, shipments = database_records(order_app)

    assert len(orders) == 4
    assert len(shipments) == 4

    assert orders[-2]["quantity"] == 1
    assert orders[-1]["quantity"] == 10


def test_order_transaction_rollback(order_app):
    """ORD-11: Shipment failure rolls back order insertion."""

    with closing(sqlite3.connect(order_app.config["DATABASE_PATH"])) as db:
        db.execute(
            """
            CREATE TRIGGER test_shipment_failure
            BEFORE INSERT ON shipments
            BEGIN
                SELECT RAISE(
                    ABORT,
                    'Synthetic transaction failure'
                );
            END;
            """
        )

        db.commit()

    client = customer_client(order_app)

    response = client.post(
        "/orders",
        data={
            "product_id": "1",
            "quantity": "2",
        },
    )

    assert response.status_code == 500
    assert b"Synthetic transaction failure" not in response.data

    orders, shipments = database_records(order_app)

    assert len(orders) == 2
    assert len(shipments) == 2


def test_read_operations_preserve_state(order_app):
    """ORD-12: GET operations do not modify business records."""

    before = database_records(order_app)

    client = customer_client(order_app)

    assert client.get("/orders").status_code == 200
    assert client.get("/orders/1001").status_code == 200

    after = database_records(order_app)

    assert before == after
