"""Focused defensive component assurance using benign fixtures."""

from secrets import token_hex

import pytest
from flask import render_template, session
from flask_wtf.csrf import generate_csrf

from apps.common.account import enforce_account_csrf
from apps.common.shipping_utility import valid_tracking_code
from apps.secured import create_app


@pytest.fixture
def secured_app(tmp_path):
    """Construct an isolated application without starting a server."""

    return create_app(
        {
            "TESTING": True,
            "SECRET_KEY": token_hex(32),
            "DATABASE_PATH": tmp_path / "unused.db",
        }
    )


def test_review_text_encoding(secured_app):
    """SC-04: Preserve ordinary text through HTML encoding."""

    with secured_app.app_context():
        output = render_template(
            "review_content.html",
            review={"content": "Research & Development"},
        )

    assert "Research &amp; Development" in output


def test_native_tracking_contract():
    """SC-08: Accept supported synthetic identifiers."""

    assert valid_tracking_code("SCL-12345")
    assert valid_tracking_code("SCL-" + "1" * 28)


def test_account_token_roundtrip(secured_app):
    """SC-10: Validate a legitimately generated account token."""

    with secured_app.test_request_context("/account"):
        token = generate_csrf()
        saved_session = dict(session)

    with secured_app.test_request_context(
        "/account",
        method="POST",
        data={"csrf_token": token},
    ):
        session.update(saved_session)
        enforce_account_csrf()
