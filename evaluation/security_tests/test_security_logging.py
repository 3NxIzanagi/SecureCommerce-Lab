"""Defensive verification of structured security logging."""

import json
import logging
import secrets
import sqlite3
from contextlib import closing
from datetime import datetime
from uuid import UUID

import pytest
from flask import Flask, g, request, session
from werkzeug.security import generate_password_hash

from apps.common import authorization
from apps.common.database import SCHEMA_PATH
from apps.common.security_logging import (
    EVENT_PREFIX,
    install_security_logging,
)
from apps.secured import create_app

EXPECTED_FIELDS = {
    "schema_version",
    "event_id",
    "timestamp",
    "request_id",
    "app_version",
    "app_variant",
    "event_type",
    "control_id",
    "user_id",
    "endpoint",
    "outcome",
    "http_status",
}


def security_events(caplog):
    """Extract structured records from captured log messages."""

    return [
        json.loads(record.getMessage()[len(EVENT_PREFIX) :])
        for record in caplog.records
        if record.getMessage().startswith(EVENT_PREFIX)
    ]


@pytest.fixture
def logging_app():
    """Create an isolated synthetic logging fixture."""

    app = Flask(__name__)

    app.config.update(
        TESTING=True,
        SECRET_KEY=secrets.token_hex(32),
        APP_VARIANT="secured",
        FIXTURE_STATUS=303,
    )

    install_security_logging(app)

    @app.route(
        "/fixture/login",
        methods=["GET", "POST"],
        endpoint="auth.login",
    )
    def synthetic_login():
        if request.method == "GET":
            return "", 200

        status = app.config["FIXTURE_STATUS"]

        if status == 303:
            session["user_id"] = 1

        return "", status

    @app.get("/fixture/scope")
    def synthetic_scope():
        authorization.require_customer_scope(1)
        return "", 200

    @app.get("/fixture/resource")
    def synthetic_resource():
        g.customer = {"id": 1}
        authorization.require_resource(None)
        return "", 200

    return app


@pytest.mark.parametrize(
    ("status", "event_type", "outcome"),
    [
        (303, "authentication_success", "success"),
        (401, "authentication_failure", "failure"),
        (400, "authentication_invalid_input", "rejected"),
        (429, "authentication_limited", "limited"),
    ],
)
def test_authentication_event_schema(logging_app, caplog, status, event_type, outcome):
    """LOG-01: Verify synthetic authentication event records."""

    logging_app.config["FIXTURE_STATUS"] = status

    caplog.set_level(logging.INFO)

    response = logging_app.test_client().post(
        "/fixture/login",
        data={"password": "private-fixture-value"},
        headers={
            "X-Request-ID": "external-fixture-id",
        },
    )

    assert response.status_code == status

    events = security_events(caplog)

    assert len(events) == 1

    event = events[0]

    assert set(event) == EXPECTED_FIELDS
    assert event["control_id"] == "SC-18"
    assert event["event_type"] == event_type
    assert event["outcome"] == outcome
    assert event["http_status"] == status
    assert event["app_variant"] == "secured"
    assert event["endpoint"] == "auth.login"

    assert UUID(event["event_id"])
    assert UUID(event["request_id"])

    assert datetime.fromisoformat(event["timestamp"]).utcoffset().total_seconds() == 0

    assert event["request_id"] == response.headers["X-Request-ID"]

    assert event["request_id"] != "external-fixture-id"

    assert "private-fixture-value" not in json.dumps(event)

    assert event["user_id"] == (1 if status == 303 else None)


@pytest.mark.parametrize(
    ("route", "event_type"),
    [
        ("/fixture/scope", "access_scope_denied"),
        ("/fixture/resource", "resource_unavailable"),
    ],
)
def test_authorisation_event(logging_app, caplog, monkeypatch, route, event_type):
    """LOG-02: Verify synthetic defensive decision logging."""

    monkeypatch.setattr(
        authorization,
        "current_customer",
        lambda: None,
    )

    caplog.set_level(logging.INFO)

    response = logging_app.test_client().get(route)

    assert response.status_code == 404

    events = security_events(caplog)

    assert len(events) == 1
    assert events[0]["control_id"] == "SC-15"
    assert events[0]["event_type"] == event_type
    assert events[0]["outcome"] == "denied"
    assert events[0]["http_status"] == 404

    assert events[0]["request_id"] == response.headers["X-Request-ID"]


@pytest.mark.parametrize(
    ("route", "status"),
    [
        ("/fixture/login", 200),
        ("/ordinary-missing-page", 404),
    ],
)
def test_unrelated_response_not_classified(logging_app, caplog, route, status):
    """LOG-03: Avoid false security event classification."""

    caplog.set_level(logging.INFO)

    response = logging_app.test_client().get(route)

    assert response.status_code == status
    assert security_events(caplog) == []


def test_event_and_request_id_independence(logging_app, caplog):
    """LOG-04: Verify independently generated identifiers."""

    caplog.set_level(logging.INFO)

    client = logging_app.test_client()

    first = client.post("/fixture/login")
    second = client.post("/fixture/login")

    events = security_events(caplog)

    assert len(events) == 2

    assert events[0]["event_id"] != events[1]["event_id"]

    assert first.headers["X-Request-ID"] != second.headers["X-Request-ID"]

    assert events[0]["request_id"] == first.headers["X-Request-ID"]

    assert events[1]["request_id"] == second.headers["X-Request-ID"]


def test_legitimate_authentication_integration(tmp_path, caplog):
    """LOG-05: Verify legitimate secured login and logout."""

    path = tmp_path / "logging.db"

    username = "loggingcustomer"
    password = "Synthetic-Logging-Test!"
    email = "loggingcustomer@example.test"

    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA_PATH.read_text())

        db.execute(
            """
            INSERT INTO users (
                id, username, password_hash,
                email, created_at
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                1,
                username,
                generate_password_hash(password),
                email,
                "2026-12-01T00:00:00Z",
            ),
        )

        db.commit()

    app = create_app(
        {
            "TESTING": True,
            "SECRET_KEY": secrets.token_hex(32),
            "DATABASE_PATH": path,
        }
    )

    caplog.set_level(logging.INFO)

    client = app.test_client()

    login = client.post(
        "/login",
        data={
            "username": username,
            "password": password,
        },
    )

    assert login.status_code == 303

    logout = client.post("/logout")

    assert logout.status_code == 303

    events = security_events(caplog)

    assert len(events) == 2

    assert events[0]["event_type"] == "authentication_success"
    assert events[1]["event_type"] == "logout_success"

    assert all(event["user_id"] == 1 for event in events)

    assert events[0]["request_id"] == login.headers["X-Request-ID"]

    assert events[1]["request_id"] == logout.headers["X-Request-ID"]

    serialized = json.dumps(events)

    assert password not in serialized
    assert email not in serialized
    assert username not in serialized
    assert app.config["SECRET_KEY"] not in serialized
