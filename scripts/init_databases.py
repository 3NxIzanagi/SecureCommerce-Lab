"""Initialise independent SecureCommerce Lab databases."""

import argparse
import json
import os
import sqlite3
import tempfile
from contextlib import closing
from pathlib import Path

from werkzeug.security import generate_password_hash

from apps.common.database import (
    DATABASE_PATHS,
    SCHEMA_PATH,
    SEED_PATH,
)

# Public synthetic credentials for local experiments only.
LAB_PASSWORDS = {
    "alice": "SCL-Alice-Lab-2026!",
    "bob": "SCL-Bob-Lab-2026!",
    "charlie": "SCL-Charlie-Lab-2026!",
    "testuser": "SCL-TestUser-Lab-2026!",
}

HASH_METHOD = "scrypt:32768:8:1"

EXPECTED_COUNTS = {
    "users": 4,
    "products": 12,
    "reviews": 16,
    "orders": 12,
    "shipments": 12,
}


def ensure_no_sidecars(path: Path) -> None:
    """Reject databases with pending journal or WAL files."""

    for suffix in ("-journal", "-wal", "-shm"):
        sidecar = Path(f"{path}{suffix}")

        if sidecar.exists():
            raise RuntimeError(f"Database sidecar exists: {sidecar}")


def populate_database(
    connection: sqlite3.Connection,
    dataset: dict,
) -> None:
    """Populate the database using parameterised queries."""

    users = [
        {
            **user,
            "password_hash": generate_password_hash(
                LAB_PASSWORDS[user["username"]],
                method=HASH_METHOD,
            ),
        }
        for user in dataset["users"]
    ]

    connection.executemany(
        """
        INSERT INTO users (
            id, username, password_hash, email, created_at
        )
        VALUES (
            :id, :username, :password_hash, :email, :created_at
        )
        """,
        users,
    )

    connection.executemany(
        """
        INSERT INTO products (
            id, name, description, price_vnd, category
        )
        VALUES (
            :id, :name, :description, :price_vnd, :category
        )
        """,
        dataset["products"],
    )

    connection.executemany(
        """
        INSERT INTO reviews (
            id, user_id, product_id,
            rating, content, created_at
        )
        VALUES (
            :id, :user_id, :product_id,
            :rating, :content, :created_at
        )
        """,
        dataset["reviews"],
    )

    connection.executemany(
        """
        INSERT INTO orders (
            id, user_id, product_id, quantity,
            unit_price_vnd, status, created_at
        )
        VALUES (
            :id, :user_id, :product_id, :quantity,
            :unit_price_vnd, :status, :created_at
        )
        """,
        dataset["orders"],
    )

    connection.executemany(
        """
        INSERT INTO shipments (
            id, order_id, tracking_code, status
        )
        VALUES (
            :id, :order_id, :tracking_code, :status
        )
        """,
        dataset["shipments"],
    )


def validate_database(
    connection: sqlite3.Connection,
) -> dict[str, int]:
    """Validate database contents before publication."""

    counts = {}

    # Table names originate from a fixed, trusted mapping.
    for table, expected in EXPECTED_COUNTS.items():
        actual = connection.execute(f"SELECT COUNT(*) FROM {table}").fetchone()[0]

        if actual != expected:
            raise ValueError(f"{table}: expected {expected}, got {actual}")

        counts[table] = actual

    integrity = connection.execute("PRAGMA integrity_check").fetchone()[0]

    if integrity != "ok":
        raise RuntimeError("Database integrity check failed.")

    if connection.execute("PRAGMA foreign_key_check").fetchall():
        raise RuntimeError("Foreign key violation detected.")

    return counts


def build_database(
    database_path: str | Path,
    *,
    replace: bool = False,
) -> dict[str, int]:
    """Build a validated database in a temporary file."""

    path = Path(database_path)
    path.parent.mkdir(parents=True, exist_ok=True)

    if path.is_symlink():
        raise ValueError("Database symlinks are not permitted.")

    if path.exists() and not replace:
        raise FileExistsError(f"Database already exists: {path}")

    if replace and not path.is_file():
        raise FileNotFoundError(path)

    ensure_no_sidecars(path)

    schema = SCHEMA_PATH.read_text(encoding="utf-8")

    dataset = json.loads(SEED_PATH.read_text(encoding="utf-8"))

    if dataset["seed_version"] != 1:
        raise ValueError("Unsupported seed version.")

    fd, temporary_name = tempfile.mkstemp(
        prefix=".scl-build-",
        suffix=".db",
        dir=path.parent,
    )

    os.close(fd)
    temporary = Path(temporary_name)

    try:
        with closing(sqlite3.connect(temporary)) as connection:
            connection.execute("PRAGMA foreign_keys = ON")

            connection.executescript(schema)

            with connection:
                populate_database(connection, dataset)
                counts = validate_database(connection)

        ensure_no_sidecars(path)

        if replace:
            # Atomically replace the stopped database.
            os.replace(temporary, path)
        else:
            # Publish without overwriting an existing file.
            os.link(temporary, path)

        return counts

    finally:
        temporary.unlink(missing_ok=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Initialise SCL databases.")

    parser.add_argument(
        "--target",
        choices=["vulnerable", "secured", "both"],
        default="both",
    )

    args = parser.parse_args()

    targets = list(DATABASE_PATHS) if args.target == "both" else [args.target]

    # Check all targets before making changes.
    for target in targets:
        if DATABASE_PATHS[target].exists():
            raise SystemExit(f"Database already exists: {DATABASE_PATHS[target]}")

    for target in targets:
        path = DATABASE_PATHS[target]
        counts = build_database(path)

        print(f"\n===== {target.upper()} DATABASE =====")
        print(f"Path: {path}")

        for table, count in counts.items():
            print(f"{table}: {count}")

        print(f"Total records: {sum(counts.values())}")
        print("[PASS] Database initialisation")


if __name__ == "__main__":
    main()
