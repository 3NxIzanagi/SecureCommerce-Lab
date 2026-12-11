"""Structured operational security event logging."""

import json
import logging
import sys
from datetime import UTC, datetime
from uuid import uuid4

from flask import (
    current_app,
    g,
    has_request_context,
    request,
    session,
)

EVENT_PREFIX = "SCL_SECURITY "
APP_VERSION = "phase05-wp05.05-dev"

EVENT_TYPES = {
    "access_scope_denied": ("SC-15", "denied", 404),
    "resource_unavailable": ("SC-15", "denied", 404),
    "authentication_success": ("SC-18", "success", 303),
    "authentication_failure": ("SC-18", "failure", 401),
    "authentication_invalid_input": ("SC-18", "rejected", 400),
    "authentication_limited": ("SC-18", "limited", 429),
    "logout_success": ("SC-18", "success", 303),
}

LOGIN_EVENTS = {
    303: "authentication_success",
    401: "authentication_failure",
    400: "authentication_invalid_input",
    429: "authentication_limited",
}


def safe_user_id(value):
    """Accept only a valid internal customer identifier."""

    if type(value) is int and 1 <= value <= 2**63 - 1:
        return value

    return None


def authenticated_user_id():
    """Read an already resolved customer identity."""

    customer = g.get("customer")

    if customer is None:
        return None

    try:
        return safe_user_id(customer["id"])
    except (KeyError, IndexError, TypeError):
        return None


def mark_access_denial(event_type):
    """Mark a defensive decision for response-time logging."""

    if event_type not in (
        "access_scope_denied",
        "resource_unavailable",
    ):
        raise ValueError("Unsupported access event")

    if has_request_context():
        g.scl_access_denial = event_type


def emit_security_event(event_type, user_id=None):
    """Serialize an allowlisted operational security event."""

    control_id, outcome, status = EVENT_TYPES[event_type]

    event = {
        "schema_version": "1.0",
        "event_id": str(uuid4()),
        "timestamp": datetime.now(UTC).isoformat(),
        "request_id": g.scl_request_id,
        "app_version": APP_VERSION,
        "app_variant": current_app.config["APP_VARIANT"],
        "event_type": event_type,
        "control_id": control_id,
        "user_id": safe_user_id(user_id),
        "endpoint": request.endpoint or "unmatched",
        "outcome": outcome,
        "http_status": status,
    }

    level = logging.INFO if outcome == "success" else logging.WARNING

    try:
        current_app.logger.log(
            level,
            "%s%s",
            EVENT_PREFIX,
            json.dumps(event, ensure_ascii=True),
        )
    except Exception:  # noqa: BLE001
        # Logging is an auxiliary delivery boundary.
        # Preserve the existing application decision.
        # Report delivery failure without sensitive metadata.
        try:
            print(
                "SCL_SECURITY_DELIVERY_FAILURE",
                file=sys.stderr,
                flush=True,
            )
        except Exception:  # noqa: BLE001, S110
            # The fallback channel is best-effort only.
            # Do not recursively invoke a failed logger.
            pass


def initialise_request_context():
    """Generate independent server-side request metadata."""

    g.scl_request_id = str(uuid4())
    g.scl_access_denial = None


def record_security_response(response):
    """Record selected security-relevant response outcomes."""

    response.headers["X-Request-ID"] = g.scl_request_id

    endpoint = request.endpoint
    status = response.status_code

    access_event = g.get("scl_access_denial")

    if access_event is not None and status == 404:
        emit_security_event(
            access_event,
            authenticated_user_id(),
        )

    if endpoint == "auth.login" and request.method == "POST":
        event_type = LOGIN_EVENTS.get(status)

        if event_type is not None:
            user_id = session.get("user_id") if status == 303 else None

            emit_security_event(event_type, user_id)

    if endpoint == "auth.logout" and status == 303:
        user_id = authenticated_user_id()

        if user_id is not None:
            emit_security_event(
                "logout_success",
                user_id,
            )

    return response


def install_security_logging(app):
    """Install request correlation and security event recording."""

    app.logger.setLevel(logging.INFO)

    app.before_request(initialise_request_context)
    app.after_request(record_security_response)
