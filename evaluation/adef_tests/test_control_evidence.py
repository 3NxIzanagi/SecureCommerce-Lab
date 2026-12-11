"""Verify control evidence classification with synthetic records."""

from collections import Counter
from dataclasses import replace

import pytest

from evaluation.adef.classification import RegressionContext
from evaluation.adef.control_evidence import (
    classify_control_batch,
    control_registry,
)
from evaluation.adef.evidence import EvidenceType, Outcome
from evaluation.adef.ingestion import (
    JUnitBatch,
    JUnitObservation,
    JUnitStatus,
)
from evaluation.adef.metrics import summarize_rates


@pytest.fixture
def metadata():
    """Synthetic evidence provenance."""

    return RegressionContext(
        run_id="synthetic-control",
        git_commit="a" * 40,
        subject_revision="synthetic-v1",
        source_state="working_tree",
        condition="synthetic-verification",
        evidence_ref="synthetic.xml",
        fixture_version=None,
        limitations=("Synthetic framework fixture.",),
    )


@pytest.fixture
def sample():
    """One synthetic control observation."""

    return JUnitObservation(
        classname="synthetic",
        name="fixture",
        status=JUnitStatus.PASSED,
        duration_seconds=0.1,
    )


@pytest.fixture
def registry():
    """Explicit synthetic control association."""

    return {
        ("synthetic", "fixture"): (
            "shared",
            "component",
            "T01",
            "SC-03",
            "Synthetic component assertion",
        )
    }


def make_batch(items):
    """Construct a synthetic batch."""

    return JUnitBatch(
        sha256="b" * 64,
        observations=tuple(items),
        suite_duration_seconds=1.0,
    )


@pytest.mark.parametrize(
    ("status", "expected"),
    [
        (JUnitStatus.PASSED, Outcome.CONTROL_PASS),
        (JUnitStatus.FAILED, Outcome.CONTROL_FAIL),
        (JUnitStatus.ERROR, Outcome.ERROR),
    ],
)
def test_control_status(metadata, sample, registry, status, expected):
    """CTL-01: Preserve control outcomes and associations."""

    result = classify_control_batch(
        make_batch([replace(sample, status=status)]),
        registry,
        metadata,
    )

    record = result.records[0]

    assert record.evidence_type == EvidenceType.CONTROL
    assert record.outcome == expected
    assert record.threat_ids == ("T01",)
    assert record.control_ids == ("SC-03",)
    assert record.limitations == metadata.limitations

    rates = summarize_rates(result.records)

    assert rates["APR"]["percentage"] is None
    assert rates["ASR"]["percentage"] is None

    if expected == Outcome.CONTROL_PASS:
        assert rates["CVPR"]["percentage"] == 100.0
    elif expected == Outcome.CONTROL_FAIL:
        assert rates["CVPR"]["percentage"] == 0.0
    else:
        assert rates["CVPR"]["percentage"] is None
        assert record.error_reason


def test_control_skipped(metadata, sample, registry):
    """CTL-02: Preserve skipped observation exclusions."""

    result = classify_control_batch(
        make_batch([replace(sample, status=JUnitStatus.SKIPPED)]),
        registry,
        metadata,
    )

    assert result.records == ()
    assert result.skipped_ids == ("synthetic::fixture",)


@pytest.mark.parametrize(
    "condition",
    ["duplicate", "missing", "unknown"],
)
def test_control_registry_rejection(metadata, sample, registry, condition):
    """CTL-03: Reject mismatched evidence batches."""

    if condition == "duplicate":
        items = [sample, sample]
    elif condition == "missing":
        items = []
    else:
        items = [replace(sample, name="unknown")]

    with pytest.raises(ValueError, match="identity|registry mismatch"):
        classify_control_batch(
            make_batch(items),
            registry,
            metadata,
        )


def test_selected_registry():
    """CTL-04: Verify the selected control inventory."""

    registry = control_registry()

    assert len(registry) == 9

    counts = Counter(item[3] for item in registry.values())

    assert counts == {
        "SC-01": 2,
        "SC-03": 5,
        "SC-15": 1,
        "SC-18": 1,
    }
