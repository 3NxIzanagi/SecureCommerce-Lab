"""Verify performance statistics using synthetic fixtures."""

import pytest

from evaluation.adef.performance import (
    measure_pair,
    summarize_pair,
    summarize_samples,
)


def test_summary_statistics():
    """PERF-01: Verify descriptive statistics."""

    result = summarize_samples([10, 20, 30, 40, 50])

    assert result["count"] == 5
    assert result["unit"] == "ns"
    assert result["mean"] == 30
    assert result["median"] == 30
    assert result["p95"] == 50
    assert result["minimum"] == 10
    assert result["maximum"] == 50
    assert result["standard_deviation"] == pytest.approx(15.8113883)


def test_single_sample():
    """PERF-02: Undefined sample standard deviation."""

    result = summarize_samples([25])

    assert result["median"] == 25
    assert result["standard_deviation"] is None


@pytest.mark.parametrize(
    ("samples", "exception"),
    [
        ([], ValueError),
        ([True], TypeError),
        ([-1], ValueError),
        ([1.5], TypeError),
    ],
)
def test_invalid_samples(samples, exception):
    """PERF-03: Reject invalid timing measurements."""

    with pytest.raises(exception):
        summarize_samples(samples)


@pytest.mark.parametrize(
    ("reference", "candidate", "expected"),
    [
        ([10, 20, 30], [20, 30, 40], 50.0),
        ([20, 40, 60], [10, 20, 30], -50.0),
        ([0, 0, 0], [1, 2, 3], None),
    ],
)
def test_overhead(reference, candidate, expected):
    """PERF-04: Verify overhead and undefined denominators."""

    result = summarize_pair(reference, candidate)

    assert result["median_overhead_percentage"] == expected


def test_unmatched_inventories():
    """PERF-05: Reject unequal measurement counts."""

    with pytest.raises(ValueError, match="Unequal"):
        summarize_pair([10], [10, 20])


def test_paired_measurements():
    """PERF-06: Verify alternating order and warm-up exclusion."""

    calls = []

    def reference():
        calls.append("reference")
        return "expected"

    def candidate():
        calls.append("candidate")
        return "expected"

    result = measure_pair(
        reference,
        candidate,
        expected="expected",
        repetitions=3,
        warmups=1,
    )

    assert calls == [
        "reference",
        "candidate",
        "candidate",
        "reference",
        "reference",
        "candidate",
        "candidate",
        "reference",
    ]

    assert len(result["samples"]["reference"]) == 3
    assert len(result["samples"]["candidate"]) == 3

    assert result["warmups"] == 1
    assert result["repetitions"] == 3


def test_unexpected_result():
    """PERF-07: Reject semantically incorrect workload results."""

    with pytest.raises(ValueError, match="Unexpected"):
        measure_pair(
            lambda: "expected",
            lambda: "different",
            expected="expected",
            repetitions=1,
            warmups=0,
        )


@pytest.mark.parametrize(
    ("repetitions", "warmups", "exception"),
    [
        (0, 1, ValueError),
        (1, -1, ValueError),
        (True, 1, TypeError),
        (1, 1.5, TypeError),
    ],
)
def test_invalid_measurement_inventory(repetitions, warmups, exception):
    """PERF-08: Reject invalid measurement configuration."""

    with pytest.raises(exception):
        measure_pair(
            lambda: "expected",
            lambda: "expected",
            expected="expected",
            repetitions=repetitions,
            warmups=warmups,
        )
