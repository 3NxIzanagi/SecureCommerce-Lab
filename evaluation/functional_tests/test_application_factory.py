"""Application foundation and isolation tests."""

import secrets
import socket
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from flask import Flask

from apps.common.database import DATABASE_PATHS, SCHEMA_PATH
from apps.secured import create_app as create_secured
from apps.vulnerable import create_app as create_vulnerable

FACTORIES = {
    "vulnerable": create_vulnerable,
    "secured": create_secured,
}


@pytest.fixture
def application_pair(tmp_path):
    """Build two isolated temporary application instances."""

    instances = {}

    for variant, factory in FACTORIES.items():
        path = tmp_path / f"{variant}.db"

        with closing(sqlite3.connect(path)) as db:
            db.executescript(SCHEMA_PATH.read_text())
            db.commit()

        instances[variant] = factory({
            "TESTING": True,
            "SECRET_KEY": secrets.token_hex(32),
            "DATABASE_PATH": path,
        })

    return instances


def test_factory_instances(application_pair):
    """AFT-01: Both factories return Flask instances."""

    for variant, app in application_pair.items():
        assert isinstance(app, Flask)
        assert app.config["APP_VARIANT"] == variant


def test_default_database_assignment(monkeypatch):
    """AFT-02: Default database assignments are correct."""

    for variant, factory in FACTORIES.items():
        monkeypatch.delenv(
            f"SCL_{variant.upper()}_DATABASE_PATH",
            raising=False,
        )

        app = factory({
            "SECRET_KEY": secrets.token_hex(32),
        })

        assert app.config["DATABASE_PATH"] == DATABASE_PATHS[variant]


def test_configuration_isolation(application_pair):
    """AFT-03: Application configurations remain independent."""

    vuln = application_pair["vulnerable"]
    secure = application_pair["secured"]

    assert vuln.config["DATABASE_PATH"] != secure.config["DATABASE_PATH"]
    assert vuln.secret_key != secure.secret_key
    assert (
        vuln.config["SESSION_COOKIE_NAME"]
        != secure.config["SESSION_COOKIE_NAME"]
    )


def test_shared_template(application_pair):
    """AFT-04: Both applications render the shared template."""

    for app in application_pair.values():
        response = app.test_client().get("/")

        assert response.status_code == 200
        assert b"SecureCommerce Lab" in response.data


def test_shared_static_assets(application_pair):
    """AFT-05: Shared CSS is accessible."""

    for app in application_pair.values():
        response = app.test_client().get(
            "/static/css/foundation.css"
        )

        assert response.status_code == 200
        assert response.mimetype == "text/css"
        response.close()


def test_health_ready(application_pair):
    """AFT-06: Healthy databases produce a minimal response."""

    for app in application_pair.values():
        response = app.test_client().get("/health")

        assert response.status_code == 200
        assert response.get_json() == {"status": "ok"}


def test_health_failure(application_pair, tmp_path):
    """AFT-07: Failure responses do not reveal configuration."""

    for app in application_pair.values():
        app.config["DATABASE_PATH"] = tmp_path / "missing.db"

        response = app.test_client().get("/health")

        assert response.status_code == 503
        assert response.get_json() == {
            "status": "unavailable"
        }


def test_missing_secret_key(monkeypatch):
    """Reject application creation without a suitable key."""

    for variant, factory in FACTORIES.items():
        monkeypatch.delenv(
            f"SCL_{variant.upper()}_SECRET_KEY",
            raising=False,
        )

        with pytest.raises(RuntimeError):
            factory()


def test_factory_does_not_bind_socket(
    application_pair, monkeypatch
):
    """AFT-08: Factory creation does not start a listener."""

    def reject_bind(*args, **kwargs):
        raise AssertionError("Unexpected socket binding")

    monkeypatch.setattr(socket.socket, "bind", reject_bind)

    for variant, factory in FACTORIES.items():
        factory(application_pair[variant].config)


def test_factory_preserves_database(application_pair):
    """AFT-09: Factory creation preserves existing data."""

    for variant, factory in FACTORIES.items():
        app = application_pair[variant]
        path = Path(app.config["DATABASE_PATH"])

        original = path.read_bytes()

        factory(app.config)

        assert path.read_bytes() == original
