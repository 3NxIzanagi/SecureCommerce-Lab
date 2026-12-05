"""Shared SQLite connection management."""

import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = PROJECT_ROOT / "data"
SCHEMA_PATH = DATA_DIR / "schema.sql"
SEED_PATH = DATA_DIR / "seed_data" / "seed_v1.json"
DATABASE_DIR = DATA_DIR / "databases"

DATABASE_PATHS = {
    "vulnerable": DATABASE_DIR / "vulnerable.db",
    "secured": DATABASE_DIR / "secured.db",
}


def connect_database(
    database_path: str | Path,
) -> sqlite3.Connection:
    """Open an existing database with integrity controls."""

    path = Path(database_path).resolve()

    if not path.is_file():
        raise FileNotFoundError(f"Database does not exist: {path}")

    # mode=rw prevents accidental creation of empty databases.
    connection = sqlite3.connect(
        f"{path.as_uri()}?mode=rw",
        uri=True,
        timeout=5.0,
    )

    connection.row_factory = sqlite3.Row

    # Foreign keys must be enabled for every connection.
    connection.execute("PRAGMA foreign_keys = ON")

    connection.execute("PRAGMA busy_timeout = 5000")

    return connection
