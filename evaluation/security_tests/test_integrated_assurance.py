"""Targeted defensive assurance for Phase 05 closure."""

import secrets
import sqlite3
from unittest.mock import Mock
from uuid import UUID

import pytest
from flask import Flask, redirect, session

from apps.common import database
from apps.common.catalogue import PRODUCT_COLUMNS
from apps.common.security_logging import (
    install_security_logging,
    mark_access_denial,
)
from apps.secured.catalogue import search_products


@pytest.mark.parametrize(
    "query",
    [
        "USB-C",
        "O'Reilly",
    ],
)
def test_parameterised_query_binding(query):
    """INT-01: Verify SQL statement and data separation."""

    db = Mock()

    expected_records = [{"id": 1, "name": "Synthetic product"}]

    db.execute.return_value.fetchall.return_value = expected_records

    result = search_products(db, query)

    expected_statement = f"""
        SELECT {PRODUCT_COLUMNS}
        FROM products
        WHERE instr(lower(name), lower(?)) > 0
           OR instr(lower(description), lower(?)) > 0
           OR instr(lower(category), lower(?)) > 0
        ORDER BY id
    """

    db.execute.assert_called_once()

    statement, parameters = db.execute.call_args.args

    assert statement.split() == expected_statement.split()
    assert parameters == (query, query, query)
    assert result is expected_records


@pytest.fixture
def logging_fixture():
    """Create isolated response and logging fixtures."""

    app = Flask(__name__)

    app.config.update(
        TESTING=True,
        SECRET_KEY=secrets.token_hex(32),
        APP_VARIANT="secured",
    )

    install_security_logging(app)

    @app.post("/fixture/login", endpoint="auth.login")
    def legitimate_login():
        session["user_id"] = 1
        return redirect("/home", code=303)

    @app.get("/fixture/unavailable")
    def unavailable_resource():
        mark_access_denial("resource_unavailable")
        return "Resource unavailable", 404

    return app


@pytest.mark.parametrize(
    ("method", "route", "expected_status"),
    [
        ("POST", "/fixture/login", 303),
        ("GET", "/fixture/unavailable", 404),
    ],
)
def test_logging_failure_preserves_response(
    logging_fixture,
    monkeypatch,
    capsys,
    method,
    route,
    expected_status,
):
    """INT-02: Preserve responses during logging failure."""

    def fail_delivery(*args, **kwargs):
        raise OSError("Synthetic logging delivery failure")

    monkeypatch.setattr(
        logging_fixture.logger,
        "log",
        fail_delivery,
    )

    client = logging_fixture.test_client()

    response = client.open(
        route,
        method=method,
    )

    assert response.status_code == expected_status
    assert UUID(response.headers["X-Request-ID"])

    if expected_status == 303:
        assert response.headers["Location"] == "/home"

        with client.session_transaction() as state:
            assert state["user_id"] == 1

    else:
        assert response.data == b"Resource unavailable"

    captured = capsys.readouterr()

    assert "SCL_SECURITY_DELIVERY_FAILURE" in captured.err
    assert "Synthetic logging delivery failure" not in captured.err


@pytest.mark.parametrize(
    "failure_mode",
    [
        "configuration-error",
        "readback-mismatch",
    ],
)
def test_database_configuration_failure_cleanup(
    tmp_path,
    monkeypatch,
    failure_mode,
):
    """INT-03: Close incomplete database connections."""

    path = tmp_path / "disposable-fixture.db"
    path.touch()

    connection = Mock(spec=sqlite3.Connection)

    if failure_mode == "configuration-error":
        connection.setconfig.side_effect = sqlite3.OperationalError(
            "Synthetic configuration failure"
        )

        expected_error = "Synthetic configuration failure"

    else:
        connection.getconfig.return_value = False

        expected_error = "SQLite security configuration verification failed"

    mocked_connect = Mock(return_value=connection)

    monkeypatch.setattr(
        database.sqlite3,
        "connect",
        mocked_connect,
    )

    with pytest.raises(
        sqlite3.OperationalError,
        match=expected_error,
    ):
        database.connect_database(path)

    mocked_connect.assert_called_once()
    connection.close.assert_called_once_with()
    connection.execute.assert_not_called()
