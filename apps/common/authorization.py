"""Centralised customer authorisation policy."""

from flask import abort

from apps.common.auth import current_customer
from apps.common.security_logging import mark_access_denial

MAX_CUSTOMER_ID = 2**63 - 1


def valid_customer_id(value):
    """Accept only valid positive integer identifiers."""

    return type(value) is int and 1 <= value <= MAX_CUSTOMER_ID


def _deny_scope():
    """Record and preserve the default-deny response."""

    mark_access_denial("access_scope_denied")
    abort(404)


def require_customer_scope(customer_id):
    """Require a valid scope matching the authenticated identity."""

    customer = current_customer()

    if customer is None:
        _deny_scope()

    try:
        authenticated_id = customer["id"]
    except (KeyError, IndexError, TypeError):
        _deny_scope()

    if not valid_customer_id(authenticated_id):
        _deny_scope()

    if not valid_customer_id(customer_id):
        _deny_scope()

    if customer_id != authenticated_id:
        _deny_scope()

    return authenticated_id


def require_resource(record):
    """Require a resource returned by an authorised lookup."""

    if record is None:
        mark_access_denial("resource_unavailable")
        abort(404)

    return record
