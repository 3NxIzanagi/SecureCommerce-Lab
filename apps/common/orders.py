"""Shared order placement and order management."""

import sqlite3
from datetime import UTC, datetime

from flask import Blueprint, abort, redirect, render_template, request, url_for

from apps.common.auth import current_customer, login_required
from apps.common.authorization import (
    require_customer_scope,
    require_resource,
)
from apps.common.factory import get_db

MAX_SQLITE_ID = 2**63 - 1
VALID_QUANTITIES = {str(n) for n in range(1, 11)}

ORDER_DETAIL_SQL = """
    SELECT
        o.id,
        o.user_id,
        o.product_id,
        o.quantity,
        o.unit_price_vnd,
        o.quantity * o.unit_price_vnd AS total_price_vnd,
        o.status,
        o.created_at,
        p.name AS product_name,
        s.tracking_code,
        s.status AS shipment_status
    FROM orders AS o
    JOIN products AS p ON p.id = o.product_id
    LEFT JOIN shipments AS s ON s.order_id = o.id
"""


def parse_product_id(value):
    """Validate an SQLite-compatible positive identifier."""

    if not (value.isascii() and value.isdecimal() and 1 <= len(value) <= 19):
        abort(400)

    identifier = int(value)

    if not 1 <= identifier <= MAX_SQLITE_ID:
        abort(400)

    return identifier


def list_customer_orders(db, customer_id):
    """Retrieve only the authenticated customer's orders."""

    customer_id = require_customer_scope(customer_id)

    return db.execute(
        ORDER_DETAIL_SQL + " WHERE o.user_id = ? ORDER BY o.id DESC",
        (customer_id,),
    ).fetchall()


def get_owned_order(db, order_id, customer_id):
    """Retrieve an order within the customer's ownership scope."""

    customer_id = require_customer_scope(customer_id)

    return db.execute(
        ORDER_DETAIL_SQL + " WHERE o.id = ? AND o.user_id = ?",
        (order_id, customer_id),
    ).fetchone()


def create_orders_blueprint(*, order_detail_lookup=get_owned_order):
    """Create authenticated order management routes."""

    orders = Blueprint("orders", __name__)

    @orders.post("/orders")
    @login_required
    def place_order():
        product_id = parse_product_id(request.form.get("product_id", ""))

        quantity = request.form.get("quantity", "")

        if quantity not in VALID_QUANTITIES:
            abort(400)

        quantity = int(quantity)
        customer = current_customer()
        db = get_db()

        timestamp = (
            datetime.now(UTC).isoformat(timespec="seconds").replace("+00:00", "Z")
        )

        try:
            with db:
                db.execute("BEGIN IMMEDIATE")

                product = db.execute(
                    """
                    SELECT id, price_vnd
                    FROM products
                    WHERE id = ?
                    """,
                    (product_id,),
                ).fetchone()

                if product is None:
                    abort(404)

                result = db.execute(
                    """
                    INSERT INTO orders (
                        user_id,
                        product_id,
                        quantity,
                        unit_price_vnd,
                        status,
                        created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        customer["id"],
                        product_id,
                        quantity,
                        product["price_vnd"],
                        "placed",
                        timestamp,
                    ),
                )

                order_id = result.lastrowid

                db.execute(
                    """
                    INSERT INTO shipments (
                        order_id,
                        tracking_code,
                        status
                    )
                    VALUES (?, ?, ?)
                    """,
                    (
                        order_id,
                        f"SCL-{order_id}",
                        "pending",
                    ),
                )

        except sqlite3.Error:
            abort(500)

        return redirect(
            url_for(
                "orders.detail",
                order_id=order_id,
            ),
            code=303,
        )

    @orders.get("/orders")
    @login_required
    def history():
        customer = current_customer()

        records = list_customer_orders(
            get_db(),
            customer["id"],
        )

        return render_template(
            "order_history.html",
            orders=records,
        )

    @orders.get("/orders/<int:order_id>")
    @login_required
    def detail(order_id):
        if not 1 <= order_id <= MAX_SQLITE_ID:
            abort(404)

        customer = current_customer()

        order = order_detail_lookup(
            get_db(),
            order_id,
            customer["id"],
        )

        order = require_resource(order)

        return render_template(
            "order_detail.html",
            order=order,
        )

    return orders
