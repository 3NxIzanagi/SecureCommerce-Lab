"""Defensive verification of SQLite connection configuration."""

import sqlite3
from contextlib import closing

import pytest

from apps.common.database import SCHEMA_PATH, connect_database


@pytest.fixture
def database_path(tmp_path):
    """Create an independent disposable database."""

    path = tmp_path / "fixture.db"

    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

        db.execute(
            """
            INSERT INTO products (
                id, name, description,
                price_vnd, category
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                1,
                "Synthetic product",
                "Database verification fixture",
                250000,
                "Testing",
            ),
        )

        db.commit()

    return path


@pytest.mark.parametrize(
    ("option_name", "expected"),
    [
        ("SQLITE_DBCONFIG_DEFENSIVE", True),
        ("SQLITE_DBCONFIG_TRUSTED_SCHEMA", False),
        ("SQLITE_DBCONFIG_ENABLE_LOAD_EXTENSION", False),
    ],
    ids=["DAT-01", "DAT-02", "DAT-03"],
)
def test_defensive_configuration(database_path, option_name, expected):
    """Verify effective defensive settings on new connections."""

    option = getattr(sqlite3, option_name)

    for _ in range(2):
        with closing(connect_database(database_path)) as db:
            assert db.getconfig(option) is expected


def test_missing_database_not_created(tmp_path):
    """DAT-04: An unavailable database is not created."""

    path = tmp_path / "missing.db"

    assert not path.exists()

    with pytest.raises(FileNotFoundError):
        connect_database(path)

    assert not path.exists()


def test_existing_connection_settings(database_path):
    """DAT-05: Preserve integrity and availability settings."""

    with closing(connect_database(database_path)) as db:
        assert db.row_factory is sqlite3.Row

        assert db.execute("PRAGMA foreign_keys").fetchone()[0] == 1

        assert db.execute("PRAGMA busy_timeout").fetchone()[0] == 5000


def test_legitimate_read(database_path):
    """DAT-06: Legitimate database reads remain available."""

    with closing(connect_database(database_path)) as db:
        row = db.execute(
            "SELECT name, price_vnd FROM products WHERE id = ?",
            (1,),
        ).fetchone()

        assert row["name"] == "Synthetic product"
        assert row["price_vnd"] == 250000


def test_legitimate_write(database_path):
    """DAT-07: Legitimate committed changes persist."""

    with closing(connect_database(database_path)) as db, db:
        db.execute(
            "UPDATE products SET price_vnd = ? WHERE id = ?",
            (300000, 1),
        )

    with closing(connect_database(database_path)) as db:
        price = db.execute(
            "SELECT price_vnd FROM products WHERE id = ?",
            (1,),
        ).fetchone()[0]

        assert price == 300000


def test_transaction_rollback(database_path):
    """DAT-08: Explicit rollback preserves committed state."""

    with closing(connect_database(database_path)) as db:
        db.execute(
            "UPDATE products SET price_vnd = ? WHERE id = ?",
            (300000, 1),
        )

        db.rollback()

    with closing(connect_database(database_path)) as db:
        price = db.execute(
            "SELECT price_vnd FROM products WHERE id = ?",
            (1,),
        ).fetchone()[0]

        assert price == 250000
