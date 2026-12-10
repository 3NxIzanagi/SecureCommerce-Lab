"""Centralised customer authorisation policy."""

from flask import abort

from apps.common.auth import current_customer

MAX_CUSTOMER_ID = 2**63 - 1


def valid_customer_id(value):
    """Accept only valid positive integer identifiers."""

    return type(value) is int and 1 <= value <= MAX_CUSTOMER_ID


def require_customer_scope(customer_id):
    """Require a valid scope matching the authenticated identity."""

    customer = current_customer()

    if customer is None:
        abort(404)

    try:
        authenticated_id = customer["id"]
    except (KeyError, IndexError, TypeError):
        abort(404)

    if not valid_customer_id(authenticated_id):
        abort(404)

    if not valid_customer_id(customer_id):
        abort(404)

    if customer_id != authenticated_id:
        abort(404)

    return authenticated_id


def require_resource(record):
    """Require a resource returned by an authorised lookup."""

    if record is None:
        abort(404)

    return record
