"""Unit verification of the ADEF evidence model."""

import json
from dataclasses import replace

import pytest

from evaluation.adef.evidence import (
    EvidenceRecord,
    EvidenceType,
    Outcome,
)


@pytest.fixture
def record():
    """Create a synthetic schema-test fixture."""

    return EvidenceRecord(
        run_id="synthetic-run-001",
        test_id="schema-fixture-001",
        evidence_type=EvidenceType.FUNCTIONAL,
        outcome=Outcome.FUNCTIONAL_PASS,
        subject_kind="application",
        subject_id="secured",
        subject_revision="synthetic-revision",
        git_commit="a" * 40,
        source_state="committed",
        condition="synthetic-schema-test",
        repetition=1,
        expected_outcome="Expected fixture result",
        observed_outcome="Observed fixture result",
        evidence_ref="synthetic-fixture-reference",
        threat_ids=("T01",),
        control_ids=("SC-01",),
        fixture_version="synthetic-v1",
    )


@pytest.mark.parametrize(
    ("evidence_type", "outcome"),
    [
        (
            EvidenceType.FUNCTIONAL,
            Outcome.FUNCTIONAL_PASS,
        ),
        (
            EvidenceType.CONTROL,
            Outcome.CONTROL_PASS,
        ),
        (
            EvidenceType.SIMULATION,
            Outcome.SIMULATION_MATCH,
        ),
        (
            EvidenceType.SECURITY,
            Outcome.LEGITIMATE_ALLOWED,
        ),
        (
            EvidenceType.PERFORMANCE,
            Outcome.PERFORMANCE_RECORDED,
        ),
    ],
)
def test_compatible_outcomes(record, evidence_type, outcome):
    """EVD-01: Accept compatible classification pairs."""

    result = replace(
        record,
        evidence_type=evidence_type,
        outcome=outcome,
        duration=0.25,
        duration_unit="s",
    )

    assert result.evidence_type == evidence_type
    assert result.outcome == outcome


@pytest.mark.parametrize(
    ("outcome", "limitations", "error_reason"),
    [
        (
            Outcome.INCONCLUSIVE,
            ("Synthetic incomplete evidence",),
            None,
        ),
        (
            Outcome.ERROR,
            (),
            "Synthetic processing failure",
        ),
    ],
)
def test_nonconclusive_outcomes(record, outcome, limitations, error_reason):
    """EVD-02: Preserve uncertainty and errors."""

    result = replace(
        record,
        outcome=outcome,
        limitations=limitations,
        error_reason=error_reason,
    )

    assert result.outcome == outcome


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        (
            {"run_id": ""},
            "Invalid run_id",
        ),
        (
            {"outcome": Outcome.CONTROL_PASS},
            "Incompatible evidence outcome",
        ),
        (
            {"threat_ids": ("T11",)},
            "Invalid threat identifiers",
        ),
        (
            {"control_ids": ("SC-19",)},
            "Invalid control identifiers",
        ),
        (
            {"control_ids": ("SC-01", "SC-01")},
            "Duplicate control identifiers",
        ),
        (
            {"repetition": 0},
            "Invalid repetition",
        ),
        (
            {"repetition": True},
            "Invalid repetition",
        ),
        (
            {"duration": -1, "duration_unit": "s"},
            "Invalid duration",
        ),
        (
            {
                "duration": float("nan"),
                "duration_unit": "s",
            },
            "Invalid duration",
        ),
        (
            {
                "duration": float("inf"),
                "duration_unit": "s",
            },
            "Invalid duration",
        ),
        (
            {"duration": True, "duration_unit": "s"},
            "Invalid duration",
        ),
        (
            {"duration": 1},
            "Duration and unit must be supplied together",
        ),
        (
            {"duration": 1, "duration_unit": "invalid"},
            "Invalid duration unit",
        ),
        (
            {"git_commit": "abc123"},
            "Invalid Git commit format",
        ),
        (
            {"outcome": Outcome.INCONCLUSIVE},
            "Inconclusive outcome requires explanation",
        ),
        (
            {"outcome": Outcome.ERROR},
            "Error outcome requires an error reason",
        ),
        (
            {"source_state": "working_tree"},
            "Uncertain provenance requires limitations",
        ),
        (
            {"fixture_version": None},
            "Uncertain provenance requires limitations",
        ),
        (
            {
                "evidence_type": EvidenceType.PERFORMANCE,
                "outcome": Outcome.PERFORMANCE_RECORDED,
            },
            "Performance outcome requires duration",
        ),
    ],
)
def test_invalid_records(record, changes, message):
    """EVD-03: Reject structurally inconsistent records."""

    with pytest.raises(ValueError, match=message):
        replace(record, **changes)


def test_json_representation(record):
    """EVD-04: Produce JSON-compatible metadata."""

    result = json.loads(json.dumps(record.to_dict()))

    assert result["schema_version"] == "1.0"
    assert result["evidence_type"] == "FUNCTIONAL"
    assert result["outcome"] == "FUNCTIONAL_PASS"
    assert result["threat_ids"] == ["T01"]
    assert result["control_ids"] == ["SC-01"]
    assert result["limitations"] == []
    assert result["duration"] is None


@pytest.mark.parametrize(
    ("changes", "message"),
    [
        (
            {"threat_ids": ["T01"]},
            "Invalid threat identifiers",
        ),
        (
            {"control_ids": ["SC-01"]},
            "Invalid control identifiers",
        ),
        (
            {"evidence_type": "FUNCTIONAL"},
            "Invalid evidence type",
        ),
        (
            {"outcome": "FUNCTIONAL_PASS"},
            "Invalid outcome",
        ),
        (
            {"limitations": []},
            "Invalid limitations",
        ),
    ],
)
def test_invalid_field_types(record, changes, message):
    """EVD-05: Reject incompatible metadata types."""

    with pytest.raises(TypeError, match=message):
        replace(record, **changes)
