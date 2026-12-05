"""Database foundation and reproducibility tests."""

import sqlite3
from contextlib import closing

import pytest
from werkzeug.security import check_password_hash

from apps.common.database import connect_database
from scripts.init_databases import (
    EXPECTED_COUNTS,
    LAB_PASSWORDS,
    build_database,
)


@pytest.fixture
def databases(tmp_path):
    """Create independent disposable databases."""

    vulnerable = tmp_path / "vulnerable.db"
    secured = tmp_path / "secured.db"

    build_database(vulnerable)
    build_database(secured)

    return vulnerable, secured


def logical_records(path):
    """Read logical records without random password hashes."""

    result = {}

    with closing(connect_database(path)) as conn:
        result["users"] = [
            tuple(row)
            for row in conn.execute(
                """
                SELECT id, username, email, created_at
                FROM users
                ORDER BY id
                """
            )
        ]

        for table in (
            "products",
            "reviews",
            "orders",
            "shipments",
        ):
            result[table] = [
                tuple(row) for row in conn.execute(f"SELECT * FROM {table} ORDER BY id")
            ]

    return result


def test_seed_record_counts(databases):
    """DBT-01: Both databases contain 56 initial records."""

    for path in databases:
        with closing(connect_database(path)) as conn:
            counts = {
                table: conn.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]
                for table in EXPECTED_COUNTS
            }

            assert counts == EXPECTED_COUNTS
            assert sum(counts.values()) == 56


def test_database_integrity(databases):
    """DBT-02: Both databases pass integrity checks."""

    for path in databases:
        with closing(connect_database(path)) as conn:
            assert conn.execute("PRAGMA integrity_check").fetchone()[0] == "ok"

            assert not conn.execute("PRAGMA foreign_key_check").fetchall()


def test_initial_logical_equivalence(databases):
    """DBT-03: Initial business records are equivalent."""

    vulnerable, secured = databases

    assert vulnerable != secured

    assert logical_records(vulnerable) == logical_records(secured)


def test_password_hashing(databases):
    """DBT-04: Synthetic passwords use valid hashes."""

    for path in databases:
        with closing(connect_database(path)) as conn:
            users = conn.execute("SELECT username, password_hash FROM users").fetchall()

            assert len(users) == 4

            for user in users:
                password = LAB_PASSWORDS[user["username"]]
                password_hash = user["password_hash"]

                assert password_hash != password

                assert password_hash.startswith("scrypt:32768:8:1$")

                assert check_password_hash(password_hash, password)

                assert not check_password_hash(password_hash, "incorrect-password")


def test_crud_operations(databases):
    """DBT-05: Valid CRUD operations succeed."""

    vulnerable, _ = databases

    with closing(connect_database(vulnerable)) as conn, conn:
        cursor = conn.execute(
            """
                INSERT INTO reviews (
                    user_id, product_id,
                    rating, content, created_at
                )
                VALUES (?, ?, ?, ?, ?)
                """,
            (
                1,
                1,
                5,
                "CRUD test review",
                "2026-12-05T00:00:00Z",
            ),
        )

        review_id = cursor.lastrowid

        row = conn.execute(
            "SELECT content FROM reviews WHERE id = ?",
            (review_id,),
        ).fetchone()

        assert row["content"] == "CRUD test review"

        conn.execute(
            "UPDATE reviews SET rating = ? WHERE id = ?",
            (4, review_id),
        )

        assert (
            conn.execute(
                "SELECT rating FROM reviews WHERE id = ?",
                (review_id,),
            ).fetchone()[0]
            == 4
        )

        conn.execute(
            "DELETE FROM reviews WHERE id = ?",
            (review_id,),
        )

        assert (
            conn.execute(
                "SELECT id FROM reviews WHERE id = ?",
                (review_id,),
            ).fetchone()
            is None
        )


def test_database_constraints(databases):
    """DBT-06: Invalid business records are rejected."""

    vulnerable, _ = databases

    invalid_operations = [
        (
            "UPDATE products SET price_vnd = ? WHERE id = 1",
            (-100,),
        ),
        (
            "UPDATE reviews SET rating = ? WHERE id = 1",
            (6,),
        ),
        (
            "UPDATE orders SET quantity = ? WHERE id = 1001",
            (0,),
        ),
        (
            "UPDATE orders SET status = ? WHERE id = 1001",
            ("invalid_status",),
        ),
        (
            "UPDATE users SET username = ? WHERE id = 2",
            ("ALICE",),
        ),
        (
            "UPDATE products SET price_vnd = ? WHERE id = 1",
            ("not-an-integer",),
        ),
    ]

    with closing(connect_database(vulnerable)) as conn:
        for statement, parameters in invalid_operations:
            with pytest.raises(sqlite3.IntegrityError), conn:
                conn.execute(statement, parameters)


def test_foreign_key_enforcement(databases):
    """DBT-07: Invalid resource relationships are rejected."""

    vulnerable, _ = databases

    with closing(connect_database(vulnerable)) as conn:
        assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1

        with pytest.raises(sqlite3.IntegrityError), conn:
            conn.execute(
                """
                    INSERT INTO reviews (
                        user_id, product_id,
                        rating, content, created_at
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                (
                    9999,
                    1,
                    5,
                    "Invalid relationship test",
                    "2026-12-05T00:00:00Z",
                ),
            )


def test_database_independence(databases):
    """DBT-08: A change in one database leaves the other intact."""

    vulnerable, secured = databases

    secured_before = logical_records(secured)

    with closing(connect_database(vulnerable)) as conn, conn:
        conn.execute(
            "UPDATE users SET email = ? WHERE id = 1",
            ("changed@example.test",),
        )

    assert logical_records(secured) == secured_before

    assert logical_records(vulnerable) != logical_records(secured)


def test_database_reset(databases):
    """DBT-09: Reset restores the selected database only."""

    vulnerable, secured = databases

    baseline = logical_records(vulnerable)
    secured_before = logical_records(secured)

    with closing(connect_database(vulnerable)) as conn, conn:
        conn.execute("DELETE FROM reviews")

    assert logical_records(vulnerable) != baseline

    counts = build_database(
        vulnerable,
        replace=True,
    )

    assert counts == EXPECTED_COUNTS
    assert logical_records(vulnerable) == baseline
    assert logical_records(secured) == secured_before


def test_prevent_accidental_overwrite(databases):
    """DBT-10: Initialisation does not overwrite a database."""

    vulnerable, _ = databases

    before = vulnerable.read_bytes()

    with pytest.raises(FileExistsError):
        build_database(vulnerable)

    assert vulnerable.read_bytes() == before
