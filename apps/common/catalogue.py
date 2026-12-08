"""Shared product catalogue routes and business logic."""

import sqlite3

from flask import Blueprint, abort, render_template, request

from apps.common.auth import current_customer
from apps.common.factory import get_db
from apps.common.reviews import list_reviews

MAX_SEARCH_LENGTH = 120

PRODUCT_COLUMNS = """
    id, name, description, price_vnd, category
"""


def list_products(db):
    """Retrieve the product catalogue."""

    return db.execute(f"SELECT {PRODUCT_COLUMNS} FROM products ORDER BY id").fetchall()


def create_catalogue_blueprint(search_products):
    """Create catalogue routes with a variant-specific search."""

    catalogue = Blueprint("catalogue", __name__)

    @catalogue.get("/products")
    def products():
        return render_template(
            "catalogue.html",
            products=list_products(get_db()),
            query="",
        )

    @catalogue.get("/products/search")
    def search():
        query = request.args.get("q", "")

        if len(query) > MAX_SEARCH_LENGTH:
            return render_template(
                "catalogue.html",
                products=[],
                query="",
                error="Search must not exceed 120 characters.",
            ), 400

        try:
            products = (
                search_products(get_db(), query) if query else list_products(get_db())
            )
        except sqlite3.Error:
            return render_template(
                "catalogue.html",
                products=[],
                query=query,
                error="Product search is unavailable.",
            ), 500

        return render_template(
            "catalogue.html",
            products=products,
            query=query,
        )

    @catalogue.get("/products/<int:product_id>")
    def detail(product_id):
        product = (
            get_db()
            .execute(
                f"""
            SELECT {PRODUCT_COLUMNS}
            FROM products
            WHERE id = ?
            """,
                (product_id,),
            )
            .fetchone()
        )

        if product is None:
            abort(404)

        return render_template(
            "product_detail.html",
            product=product,
            reviews=list_reviews(get_db(), product_id),
            customer=current_customer(),
        )

    return catalogue
