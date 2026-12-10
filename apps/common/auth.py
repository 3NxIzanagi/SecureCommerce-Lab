"""Shared customer authentication and session management."""

import secrets
from functools import wraps
from hashlib import sha256

from flask import (
    Blueprint,
    current_app,
    g,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import (
    check_password_hash,
    generate_password_hash,
)

from apps.common.factory import get_db

auth = Blueprint("auth", __name__)

MAX_PASSWORD_LENGTH = 256

# A dummy hash reduces timing differences for unknown users.
DUMMY_PASSWORD_HASH = generate_password_hash(secrets.token_hex(32))


def current_customer():
    """Retrieve the authenticated customer for this request."""

    if "customer" not in g:
        g.customer = None
        user_id = session.get("user_id")

        if user_id is not None:
            g.customer = (
                get_db()
                .execute(
                    """
                SELECT id, username, email
                FROM users
                WHERE id = ?
                """,
                    (user_id,),
                )
                .fetchone()
            )

            if g.customer is None:
                session.clear()

    return g.customer


def login_required(view):
    """Restrict a view to authenticated customers."""

    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if current_customer() is None:
            return redirect(
                url_for("auth.login"),
                code=303,
            )

        return view(*args, **kwargs)

    return wrapped_view


@auth.route("/login", methods=["GET", "POST"])
def login():
    """Authenticate a synthetic customer."""

    if request.method == "GET":
        return render_template("login.html")

    username = request.form.get("username", "").strip()
    password = request.form.get("password", "")

    if not (3 <= len(username) <= 32 and 1 <= len(password) <= MAX_PASSWORD_LENGTH):
        return render_template(
            "login.html",
            error="Invalid login input.",
        ), 400

    customer = (
        get_db()
        .execute(
            """
        SELECT id, username, password_hash
        FROM users
        WHERE username = ?
        """,
            (username,),
        )
        .fetchone()
    )

    throttle = current_app.extensions.get("scl_account_throttle")

    throttle_key = None

    if throttle is not None:
        if customer is not None:
            throttle_key = ("account", customer["id"])
        else:
            digest = sha256(username.casefold().encode("utf-8")).hexdigest()

            throttle_key = ("unknown", digest)

        remaining = throttle.retry_after(throttle_key)

        if remaining:
            return (
                render_template(
                    "login.html",
                    error="Authentication temporarily limited.",
                ),
                429,
                {"Retry-After": str(remaining)},
            )

    stored_hash = (
        customer["password_hash"] if customer is not None else DUMMY_PASSWORD_HASH
    )

    password_valid = check_password_hash(
        stored_hash,
        password,
    )

    if customer is None or not password_valid:
        if throttle is not None:
            throttle.record_failure(throttle_key)

        return render_template(
            "login.html",
            error="Invalid username or password.",
        ), 401

    if throttle is not None:
        throttle.record_success(throttle_key)

    # Remove previous session state before authentication.
    session.clear()
    session["user_id"] = customer["id"]

    return redirect(url_for("home"), code=303)


@auth.post("/logout")
@login_required
def logout():
    """Clear the current browser session."""

    session.clear()

    return redirect(url_for("home"), code=303)
