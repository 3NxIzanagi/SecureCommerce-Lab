"""Customer account management and email updates."""

import re
import sqlite3

from flask import (
    Blueprint,
    abort,
    make_response,
    redirect,
    render_template,
    request,
    url_for,
)
from flask_wtf.csrf import generate_csrf, validate_csrf
from wtforms.validators import ValidationError

from apps.common.auth import current_customer, login_required
from apps.common.factory import get_db

MAX_EMAIL_LENGTH = 254

LOCAL_PART_PATTERN = re.compile(r"[A-Za-z0-9._+-]+")

DOMAIN_LABEL_PATTERN = re.compile(r"[A-Za-z0-9](?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?")


def valid_email(email):
    """Validate the supported synthetic email format."""

    if not 3 <= len(email) <= MAX_EMAIL_LENGTH:
        return False

    if email.count("@") != 1:
        return False

    local_part, domain = email.split("@")

    if not 1 <= len(local_part) <= 64:
        return False

    if not LOCAL_PART_PATTERN.fullmatch(local_part):
        return False

    if local_part.startswith(".") or local_part.endswith(".") or ".." in local_part:
        return False

    labels = domain.split(".")

    if len(labels) < 2:
        return False

    return all(DOMAIN_LABEL_PATTERN.fullmatch(label) for label in labels)


def enforce_account_csrf():
    """Enforce SC-10 for authenticated account updates."""

    try:
        validate_csrf(
            request.form.get("csrf_token"),
            time_limit=3600,
        )
    except ValidationError:
        abort(400, description="Invalid CSRF token.")


def create_account_blueprint(*, csrf_policy=enforce_account_csrf):
    """Create the protected account blueprint."""

    account = Blueprint("account", __name__)

    @account.route("/account", methods=["GET", "POST"])
    @login_required
    def settings():
        return _account_settings(csrf_policy)

    return account


def _account_settings(csrf_policy):
    """Display and update the authenticated customer account."""

    customer = current_customer()

    if request.method == "GET":
        response = make_response(
            render_template(
                "account.html",
                customer=customer,
                account_csrf_token=generate_csrf(),
            )
        )

        response.headers["Cache-Control"] = "no-store"

        return response

    csrf_policy()

    email = request.form.get("email", "").strip()

    if not valid_email(email):
        abort(400, description="Invalid email address.")

    db = get_db()

    try:
        with db:
            db.execute(
                """
                UPDATE users
                SET email = ?
                WHERE id = ?
                """,
                (
                    email,
                    customer["id"],
                ),
            )

    except sqlite3.IntegrityError as error:
        if error.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            abort(409, description="Email is already in use.")

        abort(500)

    except sqlite3.Error:
        abort(500)

    return redirect(
        url_for("account.settings"),
        code=303,
    )
