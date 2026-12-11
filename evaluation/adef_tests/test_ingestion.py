"""Verification of offline JUnit evidence ingestion."""

import hashlib

import pytest

from evaluation.adef.ingestion import (
    JUnitStatus,
    ingest_junit,
)


def make_suite(cases, tests=1, failures=0, errors=0, skipped=0):
    """Create synthetic JUnit evidence."""

    return (
        f'<testsuite tests="{tests}" '
        f'failures="{failures}" '
        f'errors="{errors}" '
        f'skipped="{skipped}" time="1.0">'
        f"{cases}</testsuite>"
    )


def make_case(name="fixture", time="0.25", result=""):
    """Create a synthetic testcase."""

    return (
        f'<testcase classname="synthetic" '
        f'name="{name}" time="{time}">'
        f"{result}</testcase>"
    )


def write_fixture(tmp_path, text):
    """Write a disposable file and calculate its hash."""

    path = tmp_path / "fixture.xml"
    raw = text.encode("utf-8")
    path.write_bytes(raw)

    return path, hashlib.sha256(raw).hexdigest()


@pytest.mark.parametrize(
    "wrapped",
    [False, True],
)
def test_valid_ingestion(tmp_path, wrapped):
    """ING-01: Normalize supported suite structures."""

    cases = "".join(
        [
            make_case("passed"),
            make_case(
                "failed",
                result="<failure>Fixture detail</failure>",
            ),
            make_case(
                "error",
                result="<error>Fixture detail</error>",
            ),
            make_case(
                "skipped",
                result="<skipped/>",
            ),
        ]
    )

    xml = make_suite(
        cases,
        tests=4,
        failures=1,
        errors=1,
        skipped=1,
    )

    if wrapped:
        xml = f"<testsuites>{xml}</testsuites>"

    path, checksum = write_fixture(tmp_path, xml)

    result = ingest_junit(path, checksum)

    assert result.sha256 == checksum
    assert len(result.observations) == 4
    assert result.suite_duration_seconds == 1.0

    assert result.summary() == {
        "PASSED": 1,
        "FAILED": 1,
        "ERROR": 1,
        "SKIPPED": 1,
    }

    assert result.observations[0].status == (JUnitStatus.PASSED)

    assert result.observations[0].duration_seconds == 0.25

    assert "Fixture detail" not in repr(result)


def test_checksum_mismatch(tmp_path):
    """ING-02: Reject altered evidence."""

    xml = make_suite(make_case())

    path, _ = write_fixture(tmp_path, xml)

    with pytest.raises(
        ValueError,
        match="Evidence checksum mismatch",
    ):
        ingest_junit(path, "0" * 64)


def test_duplicate_identifiers(tmp_path):
    """ING-03: Reject duplicate observations."""

    xml = make_suite(
        make_case() + make_case(),
        tests=2,
    )

    path, checksum = write_fixture(tmp_path, xml)

    with pytest.raises(
        ValueError,
        match="Duplicate testcase identifier",
    ):
        ingest_junit(path, checksum)


@pytest.mark.parametrize(
    ("xml", "message"),
    [
        (
            make_suite(make_case(time="-1")),
            "Invalid duration",
        ),
        (
            make_suite(make_case(time="nan")),
            "Invalid duration",
        ),
        (
            make_suite(make_case(time="inf")),
            "Invalid duration",
        ),
        (
            "<testsuite",
            "Malformed JUnit XML",
        ),
        (
            "<!DOCTYPE testsuite>" + make_suite(make_case()),
            "Unsupported XML declaration",
        ),
        (
            make_suite(make_case(), tests=2),
            "Suite count mismatch",
        ),
        (
            make_suite(
                make_case(
                    result="<failure/><error/>",
                )
            ),
            "Conflicting testcase result elements",
        ),
        (
            make_suite('<testcase name="fixture" time="1"/>'),
            "Invalid identifier",
        ),
        (
            "<unsupported/>",
            "Unsupported JUnit root",
        ),
    ],
)
def test_invalid_evidence(tmp_path, xml, message):
    """ING-04: Reject invalid evidence structures."""

    path, checksum = write_fixture(tmp_path, xml)

    with pytest.raises(ValueError, match=message):
        ingest_junit(path, checksum)
