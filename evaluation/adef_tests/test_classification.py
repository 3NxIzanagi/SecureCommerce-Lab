"""Verification of offline regression classification."""

from collections import Counter
from dataclasses import replace

import pytest

from evaluation.adef.classification import (
    RegressionContext,
    classify_regression_batch,
    historical_phase05_subjects,
)
from evaluation.adef.evidence import (
    EvidenceType,
    Outcome,
)
from evaluation.adef.ingestion import (
    JUnitBatch,
    JUnitObservation,
    JUnitStatus,
)


@pytest.fixture
def context():
    """Synthetic provenance for framework verification."""

    return RegressionContext(
        run_id="synthetic-run",
        git_commit="a" * 40,
        subject_revision="synthetic-revision",
        source_state="working_tree",
        condition="synthetic-regression",
        evidence_ref="synthetic.xml",
        fixture_version=None,
        limitations=("Synthetic fixture metadata.",),
    )


@pytest.fixture
def observation():
    """Synthetic neutral execution result."""

    return JUnitObservation(
        classname="synthetic",
        name="test_fixture",
        status=JUnitStatus.PASSED,
        duration_seconds=0.25,
    )


@pytest.fixture
def registry():
    """Explicitly approved synthetic test identity."""

    return {
        ("synthetic", "test_fixture"): (
            "application",
            "secured",
        ),
    }


def make_batch(observations):
    """Construct a synthetic intermediate batch."""

    return JUnitBatch(
        sha256="b" * 64,
        observations=tuple(observations),
        suite_duration_seconds=1.0,
    )


@pytest.mark.parametrize(
    ("status", "outcome"),
    [
        (
            JUnitStatus.PASSED,
            Outcome.FUNCTIONAL_PASS,
        ),
        (
            JUnitStatus.FAILED,
            Outcome.FUNCTIONAL_FAIL,
        ),
        (
            JUnitStatus.ERROR,
            Outcome.ERROR,
        ),
    ],
)
def test_regression_classification(context, observation, registry, status, outcome):
    """CLS-01: Map neutral regression statuses."""

    item = replace(observation, status=status)

    result = classify_regression_batch(
        make_batch([item]),
        registry,
        context,
    )

    assert len(result.records) == 1
    assert result.skipped_ids == ()

    record = result.records[0]

    assert record.evidence_type == EvidenceType.FUNCTIONAL
    assert record.outcome == outcome
    assert record.git_commit == context.git_commit
    assert record.source_state == "working_tree"
    assert record.fixture_version is None
    assert record.limitations == context.limitations
    assert record.duration == 0.25
    assert record.duration_unit == "s"
    assert record.threat_ids == ()
    assert record.control_ids == ()

    if outcome == Outcome.ERROR:
        assert record.error_reason
    else:
        assert record.error_reason is None


def test_skipped_observation(context, observation, registry):
    """CLS-02: Exclude skipped observations."""

    item = replace(
        observation,
        status=JUnitStatus.SKIPPED,
    )

    result = classify_regression_batch(
        make_batch([item]),
        registry,
        context,
    )

    assert result.records == ()
    assert result.skipped_ids == ("synthetic::test_fixture",)


@pytest.mark.parametrize(
    ("condition", "message"),
    [
        ("duplicate", "Duplicate observation identity"),
        ("unknown", "Observation registry mismatch"),
        ("missing", "Observation registry mismatch"),
    ],
)
def test_registry_rejection(context, observation, registry, condition, message):
    """CLS-03: Reject incomplete or unapproved batches."""

    if condition == "duplicate":
        observations = [observation, observation]
    elif condition == "unknown":
        observations = [replace(observation, name="unregistered")]
    else:
        observations = []

    with pytest.raises(ValueError, match=message):
        classify_regression_batch(
            make_batch(observations),
            registry,
            context,
        )


def test_historical_registry():
    """CLS-04: Reconcile the reviewed historical inventory."""

    registry = historical_phase05_subjects()

    assert len(registry) == 126

    counts = Counter(subject_id for _, subject_id in registry.values())

    assert counts == {
        "vulnerable": 52,
        "secured": 54,
        "shared-infrastructure": 20,
    }
