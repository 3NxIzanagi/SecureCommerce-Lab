"""Restore one stopped SCL database to its canonical state."""

import argparse

from apps.common.database import DATABASE_PATHS
from scripts.init_databases import build_database


def main() -> None:
    parser = argparse.ArgumentParser(description="Reset a stopped SCL database.")

    parser.add_argument(
        "target",
        choices=["vulnerable", "secured"],
    )

    parser.add_argument(
        "--confirm",
        action="store_true",
        help="Confirm replacement of the selected database.",
    )

    args = parser.parse_args()

    if not args.confirm:
        parser.error("Reset requires explicit --confirm.")

    path = DATABASE_PATHS[args.target]

    counts = build_database(
        path,
        replace=True,
    )

    print("===== DATABASE RESET =====")
    print(f"Target: {args.target}")
    print(f"Database: {path}")
    print(f"Restored records: {sum(counts.values())}")
    print("[PASS] Canonical database state restored")


if __name__ == "__main__":
    main()
