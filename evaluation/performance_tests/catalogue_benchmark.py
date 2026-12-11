"""Measure equivalent benign catalogue operations offline."""

import hashlib
import json
import platform
import secrets
import sqlite3
from contextlib import closing
from functools import partial
from pathlib import Path
from tempfile import TemporaryDirectory
from time import get_clock_info

from apps.common.database import SCHEMA_PATH
from apps.secured import create_app as create_secured
from apps.vulnerable import create_app as create_reference
from evaluation.adef.evidence import (
    EvidenceRecord,
    EvidenceType,
    Outcome,
)
from evaluation.adef.performance import measure_pair

PRODUCTS = (
    (
        1,
        "Wireless Mouse",
        "Compact pointing device",
        250000,
        "Peripherals",
    ),
    (
        2,
        "USB-C Hub",
        "Multiport adapter",
        450000,
        "Connectivity",
    ),
    (
        3,
        "Keyboard 100%_Size",
        "Full-size mechanical keyboard",
        850000,
        "Peripherals",
    ),
)

ARTIFACT = "evidence/phase06/cp67-catalogue-performance.json"

WORKLOADS = (
    (
        "catalogue-listing",
        "/products",
        {},
        (
            "Wireless Mouse",
            "USB-C Hub",
            "Keyboard 100%_Size",
        ),
        (True, True, True),
    ),
    (
        "normal-product-search",
        "/products/search",
        {"q": "wireless"},
        (
            "Wireless Mouse",
            "USB-C Hub",
            "Keyboard 100%_Size",
        ),
        (True, False, False),
    ),
    (
        "product-detail",
        "/products/1",
        {},
        (
            "Wireless Mouse",
            "250,000 VND",
        ),
        (True, True),
    ),
)

LIMITATIONS = (
    "In-process Flask test-client measurements.",
    "Three synthetic products and read-only workloads.",
    "Timing includes response marker extraction.",
    "No deployed network or browser latency measured.",
    "Reference and secured variants retain shared protections.",
    "Variant differences cannot be attributed to individual controls.",
    "One sequential benchmark run on one virtual machine.",
    "Benchmark adapter changes were uncommitted during execution.",
)


def digest(path):
    """Calculate SHA-256 for an explicitly selected file."""

    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def create_fixture(path):
    """Create a disposable synthetic catalogue database."""

    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))

        db.executemany(
            """
            INSERT INTO products (
                id, name, description, price_vnd, category
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            PRODUCTS,
        )

        db.commit()


def response_signature(client, path, query, markers):
    """Return the status and selected business-content indicators."""

    response = client.get(
        path,
        query_string=query,
    )

    content = response.data

    return (
        response.status_code,
        tuple(marker.encode("utf-8") in content for marker in markers),
    )


def run_catalogue_benchmark(git_commit):
    """Measure fixed legitimate workloads using temporary fixtures."""

    fixture_definition = {
        "products": PRODUCTS,
        "schema_sha256": digest(SCHEMA_PATH),
    }

    fixture_hash = hashlib.sha256(
        json.dumps(
            fixture_definition,
            sort_keys=True,
        ).encode("utf-8")
    ).hexdigest()

    fixture_version = f"catalogue-v1:{fixture_hash}"

    results = []
    records = []

    with TemporaryDirectory(prefix="scl-performance-") as directory:
        root = Path(directory)

        paths = {
            "vulnerable": root / "reference.db",
            "secured": root / "secured.db",
        }

        factories = {
            "vulnerable": create_reference,
            "secured": create_secured,
        }

        clients = {}
        original_hashes = {}

        for variant, path in paths.items():
            create_fixture(path)
            original_hashes[variant] = digest(path)

            app = factories[variant](
                {
                    "TESTING": True,
                    "SECRET_KEY": secrets.token_hex(32),
                    "DATABASE_PATH": path,
                }
            )

            clients[variant] = app.test_client()

        for name, path, query, markers, expected_markers in WORKLOADS:
            reference = partial(
                response_signature,
                clients["vulnerable"],
                path,
                query,
                markers,
            )

            candidate = partial(
                response_signature,
                clients["secured"],
                path,
                query,
                markers,
            )

            measurement = measure_pair(
                reference,
                candidate,
                expected=(200, expected_markers),
                repetitions=30,
                warmups=5,
            )

            results.append(
                {
                    "workload": name,
                    "expected_status": 200,
                    "markers": list(markers),
                    "expected_markers": list(expected_markers),
                    **measurement,
                }
            )

            for label, variant in (
                ("reference", "vulnerable"),
                ("candidate", "secured"),
            ):
                for index, duration in enumerate(
                    measurement["samples"][label],
                    start=1,
                ):
                    records.append(
                        EvidenceRecord(
                            run_id="phase06-cp67",
                            test_id=f"{name}:{variant}",
                            evidence_type=EvidenceType.PERFORMANCE,
                            outcome=Outcome.PERFORMANCE_RECORDED,
                            subject_kind="application",
                            subject_id=variant,
                            subject_revision=(git_commit + " application sources"),
                            git_commit=git_commit,
                            source_state="working_tree",
                            condition=name,
                            repetition=index,
                            expected_outcome=("HTTP 200 and expected product markers"),
                            observed_outcome=("Expected response signature verified"),
                            evidence_ref=ARTIFACT,
                            fixture_version=fixture_version,
                            duration=duration,
                            duration_unit="ns",
                            limitations=LIMITATIONS,
                        )
                    )

        for variant, path in paths.items():
            if digest(path) != original_hashes[variant]:
                raise ValueError("Read-only workload modified the fixture database.")

    return {
        "scope": "offline-legitimate-catalogue-benchmark",
        "git_commit": git_commit,
        "fixture_version": fixture_version,
        "fixture_definition": fixture_definition,
        "environment": {
            "python": platform.python_version(),
            "sqlite": sqlite3.sqlite_version,
            "clock": "perf_counter_ns",
            "clock_resolution_seconds": (get_clock_info("perf_counter").resolution),
        },
        "source_sha256": {
            "evaluation/adef/performance.py": digest("evaluation/adef/performance.py"),
            "evaluation/performance_tests/catalogue_benchmark.py": digest(
                "evaluation/performance_tests/catalogue_benchmark.py"
            ),
        },
        "fixture_database_integrity": "unchanged",
        "limitations": list(LIMITATIONS),
        "results": results,
        "records": [record.to_dict() for record in records],
    }
