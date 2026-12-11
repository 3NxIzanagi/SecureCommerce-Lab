"""Timing and statistics for bounded legitimate workloads."""

import math
import statistics
from time import perf_counter_ns


def summarize_samples(samples):
    """Summarize non-negative integer nanosecond measurements."""

    samples = tuple(samples)

    if not samples:
        raise ValueError("No performance samples.")

    if any(type(value) is not int for value in samples):
        raise TypeError("Invalid sample type.")

    if min(samples) < 0:
        raise ValueError("Negative performance sample.")

    ordered = sorted(samples)
    count = len(ordered)
    p95_index = math.ceil(0.95 * count) - 1

    return {
        "count": count,
        "unit": "ns",
        "minimum": ordered[0],
        "maximum": ordered[-1],
        "mean": statistics.mean(ordered),
        "median": statistics.median(ordered),
        "standard_deviation": (statistics.stdev(ordered) if count > 1 else None),
        "p95": ordered[p95_index],
    }


def summarize_pair(reference, candidate):
    """Compare matched measurement inventories."""

    reference = tuple(reference)
    candidate = tuple(candidate)

    if len(reference) != len(candidate):
        raise ValueError("Unequal measurement inventories.")

    baseline = summarize_samples(reference)
    comparison = summarize_samples(candidate)

    denominator = baseline["median"]

    overhead = (
        100.0 * (comparison["median"] - denominator) / denominator
        if denominator
        else None
    )

    return {
        "reference": baseline,
        "candidate": comparison,
        "median_overhead_percentage": overhead,
    }


def measure_pair(
    reference,
    candidate,
    expected,
    repetitions=30,
    warmups=5,
):
    """Measure matched read-only workloads in alternating order."""

    if type(repetitions) is not int:
        raise TypeError("Invalid repetition type.")

    if type(warmups) is not int:
        raise TypeError("Invalid warm-up type.")

    if repetitions < 1 or warmups < 0:
        raise ValueError("Invalid measurement inventory.")

    workloads = {
        "reference": reference,
        "candidate": candidate,
    }

    samples = {
        "reference": [],
        "candidate": [],
    }

    for index in range(warmups + repetitions):
        order = (
            ("reference", "candidate") if index % 2 == 0 else ("candidate", "reference")
        )

        for label in order:
            started = perf_counter_ns()
            result = workloads[label]()
            elapsed = perf_counter_ns() - started

            if result != expected:
                raise ValueError("Unexpected legitimate workload result.")

            if index >= warmups:
                samples[label].append(elapsed)

    return {
        "warmups": warmups,
        "repetitions": repetitions,
        "samples": samples,
        "statistics": summarize_pair(
            samples["reference"],
            samples["candidate"],
        ),
    }
