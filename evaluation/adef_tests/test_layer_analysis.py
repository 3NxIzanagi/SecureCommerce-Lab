"""Verify synthetic model property coverage and isolation."""

import pytest

from evaluation.adef.evidence import EvidenceType, Outcome
from evaluation.adef.layer_analysis import (
    contribution_summary,
    evaluate_models,
    property_coverage,
)
from evaluation.adef.metrics import summarize_rates


@pytest.mark.parametrize(
    ("model", "controls", "count", "total"),
    [
        ("ABL-01", ("SC-04",), 1, 2),
        ("ABL-01", ("SC-05",), 1, 2),
        ("ABL-01", ("SC-04", "SC-05"), 2, 2),
        ("ABL-02", ("SC-10",), 1, 3),
        ("ABL-02", ("SC-11",), 1, 3),
        ("ABL-02", ("SC-12",), 1, 3),
        ("ABL-02", ("SC-10", "SC-11", "SC-12"), 3, 3),
        ("ABL-03", ("SC-16",), 1, 2),
        ("ABL-03", ("SC-17",), 1, 2),
        ("ABL-03", ("SC-16", "SC-17"), 2, 2),
    ],
)
def test_property_coverage(model, controls, count, total):
    """ABL-T01: Verify declared model coverage arithmetic."""

    result = property_coverage(model, controls)

    assert result["numerator"] == count
    assert result["denominator"] == total
    assert result["percentage"] == pytest.approx(100 * count / total)


@pytest.mark.parametrize(
    ("controls", "message"),
    [
        (("SC-04", "SC-04"), "Duplicate"),
        (("SC-19",), "Unknown"),
    ],
)
def test_invalid_model_controls(controls, message):
    """ABL-T02: Reject inconsistent model references."""

    with pytest.raises(ValueError, match=message):
        property_coverage("ABL-01", controls)


def test_model_evidence_and_metrics():
    """ABL-T03: Separate simulation and empirical outcomes."""

    results, records = evaluate_models(
        "synthetic-test",
        "a" * 40,
    )

    assert len(results) == 10
    assert len(records) == 10
    assert len(contribution_summary(results)) == 7

    assert all(
        record.evidence_type == EvidenceType.SIMULATION
        and record.outcome == Outcome.SIMULATION_MATCH
        and record.limitations
        for record in records
    )

    rates = summarize_rates(records)

    assert rates["SOR"]["percentage"] == 100.0
    assert rates["ASR"]["percentage"] is None
    assert rates["APR"]["percentage"] is None
    assert rates["FPR"]["percentage"] is None
