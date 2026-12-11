"""Verify report data validation with synthetic fixtures."""

import hashlib
from dataclasses import replace

import pytest

from evaluation.adef.evidence import (
    EvidenceRecord,
    EvidenceType,
    Outcome,
)
from evaluation.adef.performance import summarize_pair
from evaluation.adef.reporting import (
    read_verified,
    restore_record,
    verify_performance,
)


@pytest.fixture
def evidence_record():
    """Provide synthetic metadata for reporting verification."""

    return EvidenceRecord(
        run_id="synthetic-report",
        test_id="fixture",
        evidence_type=EvidenceType.FUNCTIONAL,
        outcome=Outcome.FUNCTIONAL_PASS,
        subject_kind="application",
        subject_id="secured",
        subject_revision="synthetic-v1",
        git_commit="a" * 40,
        source_state="committed",
        condition="synthetic",
        repetition=1,
        expected_outcome="Synthetic expectation",
        observed_outcome="Synthetic observation",
        evidence_ref="synthetic-fixture",
        fixture_version="synthetic-v1",
        limitations=("Synthetic fixture only.",),
    )


def test_record_roundtrip(evidence_record):
    """REP-01: Preserve validated schema data."""

    assert restore_record(evidence_record.to_dict()) == evidence_record


@pytest.mark.parametrize(
    ("change", "exception"),
    [
        ("version", ValueError),
        ("missing", ValueError),
        ("extra", ValueError),
        ("metadata", TypeError),
    ],
)
def test_invalid_serialized_record(evidence_record, change, exception):
    """REP-02: Reject invalid serialized evidence."""

    data = evidence_record.to_dict()

    if change == "version":
        data["schema_version"] = "unsupported"
    elif change == "missing":
        del data["test_id"]
    elif change == "extra":
        data["unexpected_field"] = True
    else:
        data["limitations"] = "invalid"

    with pytest.raises(exception):
        restore_record(data)


def test_verified_artifact(tmp_path):
    """REP-03: Detect an artifact integrity mismatch."""

    path = tmp_path / "fixture.json"
    original = b'{"synthetic": true}'

    path.write_bytes(original)
    checksum = hashlib.sha256(original).hexdigest()

    assert read_verified(path, checksum) == original

    path.write_bytes(b'{"synthetic": false}')

    with pytest.raises(ValueError, match="checksum mismatch"):
        read_verified(path, checksum)


@pytest.mark.parametrize(
    "mismatch",
    [False, True],
)
def test_performance_reconciliation(evidence_record, mismatch):
    """REP-04: Reconcile reported durations against raw samples."""

    reference = [10, 20]
    candidate = [20, 30]

    results = [
        {
            "workload": "fixture",
            "samples": {
                "reference": reference,
                "candidate": candidate,
            },
            "statistics": summarize_pair(
                reference,
                candidate,
            ),
        }
    ]

    records = []

    for variant, samples in (
        ("vulnerable", reference),
        ("secured", candidate),
    ):
        for index, sample in enumerate(samples, start=1):
            records.append(
                replace(
                    evidence_record,
                    test_id=f"fixture:{variant}",
                    subject_id=variant,
                    repetition=index,
                    evidence_type=EvidenceType.PERFORMANCE,
                    outcome=Outcome.PERFORMANCE_RECORDED,
                    duration=sample,
                    duration_unit="ns",
                )
            )

    if mismatch:
        records[0] = replace(records[0], duration=999)

        with pytest.raises(
            ValueError,
            match="Performance record mismatch",
        ):
            verify_performance(results, records)
    else:
        verified = verify_performance(results, records)

        assert len(verified) == 1
        assert verified[0]["reference"]["median"] == 15
