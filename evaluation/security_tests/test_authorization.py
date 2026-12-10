"""Component verification of centralised authorisation."""

import pytest
from werkzeug.exceptions import NotFound

from apps.common import authorization


def test_valid_customer_scope(monkeypatch):
    """AZ-01: Valid authenticated scope is accepted."""

    monkeypatch.setattr(
        authorization,
        "current_customer",
        lambda: {"id": 1},
    )

    assert authorization.require_customer_scope(1) == 1


@pytest.mark.parametrize(
    ("customer", "requested_id"),
    [
        (None, 1),
        ({}, 1),
        ({"id": 1}, 2),
        ({"id": 1}, True),
        ({"id": 0}, 0),
        ({"id": "1"}, 1),
        ({"id": 2**63}, 2**63),
    ],
    ids=[
        "missing-identity",
        "missing-identifier",
        "inconsistent-scope",
        "invalid-boolean",
        "invalid-zero",
        "invalid-type",
        "out-of-range",
    ],
)
def test_default_deny_scope(monkeypatch, customer, requested_id):
    """AZ-02: Unestablished customer scopes are denied."""

    monkeypatch.setattr(
        authorization,
        "current_customer",
        lambda: customer,
    )

    with pytest.raises(NotFound):
        authorization.require_customer_scope(requested_id)


def test_available_resource():
    """AZ-03: An authorised lookup result is preserved."""

    record = {"id": 1, "description": "Synthetic record"}

    assert authorization.require_resource(record) is record


def test_unavailable_resource():
    """AZ-04: An unavailable resource is denied."""

    with pytest.raises(NotFound):
        authorization.require_resource(None)
