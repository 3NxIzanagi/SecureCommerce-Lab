"""Verify metric arithmetic using synthetic evidence only."""

import pytest

from evaluation.adef.evidence import (
    EvidenceRecord,
    EvidenceType,
    Outcome,
)
from evaluation.adef.metrics import (
    conclusive_rates,
    record_key,
    summarize_rates,
)


def make_record(index, evidence_type, outcome):
    """Create a synthetic metric-verification record."""

    return EvidenceRecord(
        run_id="synthetic-metrics",
        test_id=f"fixture-{index}",
        evidence_type=evidence_type,
        outcome=outcome,
        subject_kind="application",
        subject_id="secured",
        subject_revision="synthetic-v1",
        git_commit="a" * 40,
        source_state="committed",
        condition="synthetic-verification",
        repetition=1,
        expected_outcome="Synthetic expectation",
        observed_outcome="Synthetic observation",
        evidence_ref="synthetic-fixture",
        fixture_version="synthetic-v1",
        limitations=("Synthetic evidence only.",),
        error_reason=("Synthetic error" if outcome == Outcome.ERROR else None),
    )


def test_empty_denominators():
    """MET-01: Undefined rates remain undefined."""

    result = summarize_rates([])

    assert len(result) == 6

    for rate in result.values():
        assert rate["numerator"] == 0
        assert rate["denominator"] == 0
        assert rate["percentage"] is None


@pytest.mark.parametrize(
    ("metric", "kind", "positive", "negative"),
    [
        (
            "FTPR",
            EvidenceType.FUNCTIONAL,
            Outcome.FUNCTIONAL_PASS,
            Outcome.FUNCTIONAL_FAIL,
        ),
        (
            "CVPR",
            EvidenceType.CONTROL,
            Outcome.CONTROL_PASS,
            Outcome.CONTROL_FAIL,
        ),
        (
            "SOR",
            EvidenceType.SIMULATION,
            Outcome.SIMULATION_MATCH,
            Outcome.SIMULATION_MISMATCH,
        ),
    ],
)
def test_evidence_family_rates(metric, kind, positive, negative):
    """MET-02: Calculate independent evidence-family rates."""

    records = [
        make_record(1, kind, positive),
        make_record(2, kind, positive),
        make_record(3, kind, negative),
        make_record(4, kind, Outcome.ERROR),
        make_record(5, kind, Outcome.INCONCLUSIVE),
    ]

    result = summarize_rates(records)[metric]

    assert result["numerator"] == 2
    assert result["denominator"] == 3
    assert result["percentage"] == pytest.approx(200 / 3)
    assert result["excluded"]["error"] == 1
    assert result["excluded"]["inconclusive"] == 1


def test_security_review_required():
    """MET-03: Unreviewed security records are excluded."""

    record = make_record(
        1,
        EvidenceType.SECURITY,
        Outcome.ATTACK_PREVENTED,
    )

    result = summarize_rates([record])

    assert result["APR"]["percentage"] is None
    assert result["APR"]["excluded"]["not_reviewed"] == 1


def test_reviewed_security_arithmetic():
    """MET-04: Separate adverse and legitimate decisions."""

    outcomes = (
        Outcome.ATTACK_SUCCEEDED,
        Outcome.ATTACK_PREVENTED,
        Outcome.ATTACK_PREVENTED,
        Outcome.LEGITIMATE_ALLOWED,
        Outcome.LEGITIMATE_BLOCKED,
    )

    records = [
        make_record(index, EvidenceType.SECURITY, outcome)
        for index, outcome in enumerate(outcomes)
    ]

    result = summarize_rates(
        records,
        [record_key(record) for record in records],
    )

    assert result["ASR"]["percentage"] == pytest.approx(100 / 3)

    assert result["APR"]["percentage"] == pytest.approx(200 / 3)

    assert result["FPR"]["percentage"] == 50.0
    assert result["FTPR"]["percentage"] is None


def test_duplicate_observations():
    """MET-05: Prevent duplicate counting."""

    record = make_record(
        1,
        EvidenceType.FUNCTIONAL,
        Outcome.FUNCTIONAL_PASS,
    )

    with pytest.raises(ValueError, match="Duplicate"):
        summarize_rates([record, record])


def test_invalid_review_reference():
    """MET-06: Reject review references to non-security data."""

    record = make_record(
        1,
        EvidenceType.FUNCTIONAL,
        Outcome.FUNCTIONAL_PASS,
    )

    with pytest.raises(ValueError, match="Invalid security"):
        summarize_rates(
            [record],
            [record_key(record)],
        )


def test_conclusive_result_rate():
    """MET-07: Retain errors in attempted-observation counts."""

    records = [
        make_record(
            1,
            EvidenceType.FUNCTIONAL,
            Outcome.FUNCTIONAL_PASS,
        ),
        make_record(
            2,
            EvidenceType.FUNCTIONAL,
            Outcome.ERROR,
        ),
        make_record(
            3,
            EvidenceType.FUNCTIONAL,
            Outcome.INCONCLUSIVE,
        ),
    ]

    result = conclusive_rates(records)

    assert len(result) == 1
    assert result[0]["numerator"] == 1
    assert result[0]["denominator"] == 3
    assert result[0]["percentage"] == pytest.approx(100 / 3)


def test_evidence_categories_remain_separate():
    """MET-08: Do not aggregate incompatible categories."""

    records = [
        make_record(
            1,
            EvidenceType.FUNCTIONAL,
            Outcome.FUNCTIONAL_PASS,
        ),
        make_record(
            2,
            EvidenceType.CONTROL,
            Outcome.CONTROL_PASS,
        ),
    ]

    result = conclusive_rates(records)

    assert len(result) == 2
    assert {item["evidence_type"] for item in result} == {"FUNCTIONAL", "CONTROL"}
