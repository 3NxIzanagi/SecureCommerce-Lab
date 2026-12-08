"""Shared product review management."""

from datetime import UTC, datetime

from flask import Blueprint, abort, redirect, request, url_for

from apps.common.auth import current_customer, login_required
from apps.common.factory import get_db

reviews = Blueprint("reviews", __name__)

MAX_REVIEW_LENGTH = 2000


def list_reviews(db, product_id):
    """Retrieve reviews associated with one product."""

    return db.execute(
        """
        SELECT
            reviews.id,
            reviews.rating,
            reviews.content,
            reviews.created_at,
            users.username
        FROM reviews
        JOIN users ON users.id = reviews.user_id
        WHERE reviews.product_id = ?
        ORDER BY reviews.id DESC
        """,
        (product_id,),
    ).fetchall()


@reviews.post("/products/<int:product_id>/reviews")
@login_required
def submit_review(product_id):
    """Store a review from an authenticated customer."""

    db = get_db()

    product = db.execute(
        "SELECT id FROM products WHERE id = ?",
        (product_id,),
    ).fetchone()

    if product is None:
        abort(404)

    rating = request.form.get("rating", "")
    content = request.form.get("content", "")

    if rating not in {"1", "2", "3", "4", "5"}:
        abort(400)

    if not (
        1 <= len(content) <= MAX_REVIEW_LENGTH
        and content.strip()
    ):
        abort(400)

    customer = current_customer()

    timestamp = datetime.now(UTC).isoformat(
        timespec="seconds"
    ).replace("+00:00", "Z")

    with db:
        db.execute(
            """
            INSERT INTO reviews (
                user_id,
                product_id,
                rating,
                content,
                created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                customer["id"],
                product_id,
                int(rating),
                content,
                timestamp,
            ),
        )

    return redirect(
        url_for(
            "catalogue.detail",
            product_id=product_id,
        ),
        code=303,
    )
