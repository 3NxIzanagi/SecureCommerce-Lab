"""Generate consolidated reports from explicitly selected local evidence."""

import hashlib
import json
from collections import Counter
from dataclasses import fields
from pathlib import Path

from evaluation.adef.classification import (
    RegressionContext,
    classify_regression_batch,
    historical_phase05_subjects,
)
from evaluation.adef.control_evidence import control_registry
from evaluation.adef.evidence import (
    EvidenceRecord,
    EvidenceType,
    Outcome,
)
from evaluation.adef.ingestion import ingest_junit
from evaluation.adef.metrics import (
    conclusive_rates,
    summarize_rates,
)
from evaluation.adef.performance import summarize_pair

SOURCE_HASHES = {
    "evidence/phase05/cp60d-functional-regression.xml": "a12a07e13ef348ca5c6fa964e7e5fe7f60802afc02db41dedcdfb33804aa8648",
    "evidence/phase06/cp65-control-assurance.xml": "d6d8399447e37cbf3b35eb82f5f513ebcb1e6b289b55d326b92714c5627f9807",
    "evidence/phase06/cp65-control-records.json": "546a616261c54b24aaa2959b3150a14f1912768c8e4f7f741fcb8900d2a3ecea",
    "evidence/phase06/cp66-model-results.json": "d20c4d60d12cb3ed265ef4d2d86390f6e783d26af9f12da9c6e14acced8b9e57",
    "evidence/phase06/cp67-catalogue-performance.json": "f539655f823870244a5f380805b7f7b12a8aef2368b68f21bac3c4de34a02d90",
}

REPORT_LIMITATIONS = (
    "Functional results describe 126 selected historical cases.",
    "Control results describe nine selected component assertions.",
    "Simulation results describe declared synthetic properties.",
    "Performance results describe one in-process VM benchmark.",
    "Checksums do not independently establish evidence authenticity.",
    "No reviewed empirical attack outcome evidence is available.",
    "The combined inventory is not a sample of independent attacks.",
)


def read_verified(path, checksum):
    """Read an explicitly selected local artifact and verify its hash."""

    raw = Path(path).read_bytes()

    if hashlib.sha256(raw).hexdigest() != checksum:
        raise ValueError("Evidence checksum mismatch.")

    return raw


def restore_record(data):
    """Reconstruct a structurally validated evidence record."""

    if not isinstance(data, dict):
        raise TypeError("Expected evidence record dictionary.")

    expected = {field.name for field in fields(EvidenceRecord)}

    if set(data) != expected:
        raise ValueError("Evidence schema fields mismatch.")

    values = dict(data)

    if values.pop("schema_version") != "1.0":
        raise ValueError("Unsupported evidence schema version.")

    values["evidence_type"] = EvidenceType(values["evidence_type"])

    values["outcome"] = Outcome(values["outcome"])

    for name in (
        "threat_ids",
        "control_ids",
        "limitations",
    ):
        if not isinstance(values[name], list):
            raise TypeError("Expected serialized metadata list.")

        values[name] = tuple(values[name])

    return EvidenceRecord(**values)


def load_verified_payload(path):
    """Load a known JSON artifact using its reference checksum."""

    return json.loads(read_verified(path, SOURCE_HASHES[path]))


def verify_performance(results, records):
    """Reconcile raw timings, calculated statistics and records."""

    expected = {}
    summaries = []

    for row in results:
        workload = row["workload"]
        samples = row["samples"]

        calculated = summarize_pair(
            samples["reference"],
            samples["candidate"],
        )

        if calculated != row["statistics"]:
            raise ValueError("Performance statistics mismatch.")

        for label, variant in (
            ("reference", "vulnerable"),
            ("candidate", "secured"),
        ):
            for index, duration in enumerate(
                samples[label],
                start=1,
            ):
                key = (
                    f"{workload}:{variant}",
                    variant,
                    index,
                )

                if key in expected:
                    raise ValueError("Duplicate performance sample.")

                expected[key] = duration

        summaries.append(
            {
                "workload": workload,
                **calculated,
            }
        )

    actual = {}

    for record in records:
        if (
            record.evidence_type != EvidenceType.PERFORMANCE
            or record.outcome != Outcome.PERFORMANCE_RECORDED
            or record.duration_unit != "ns"
        ):
            raise ValueError("Invalid performance evidence category.")

        key = (
            record.test_id,
            record.subject_id,
            record.repetition,
        )

        if key in actual:
            raise ValueError("Duplicate performance record.")

        actual[key] = record.duration

    if expected != actual:
        raise ValueError("Performance record mismatch.")

    return summaries


def build_report(generation_revision):
    """Consolidate the reviewed Phase 05 and Phase 06 artifacts."""

    for path, checksum in SOURCE_HASHES.items():
        read_verified(path, checksum)

    historical_path = "evidence/phase05/cp60d-functional-regression.xml"

    historical = ingest_junit(
        historical_path,
        SOURCE_HASHES[historical_path],
    )

    metadata = RegressionContext(
        run_id="phase05-cp60d",
        git_commit="cf994a856dea7cb540832f51fee7a9d6c3427534",
        subject_revision="cf994a8 with uncommitted Task 60 changes",
        source_state="working_tree",
        condition="selected-development-regression",
        evidence_ref=historical_path,
        fixture_version=None,
        limitations=(
            "Historical working-tree source was not fully hashed.",
            "Exact fixture version is unavailable.",
            "JUnit records assertion outcomes, not attack outcomes.",
            "Eighteen functional inventory cases were deselected.",
            "Repetition identifies the recorded occurrence only.",
        ),
    )

    functional = classify_regression_batch(
        historical,
        historical_phase05_subjects(),
        metadata,
    )

    control_path = "evidence/phase06/cp65-control-records.json"

    model_path = "evidence/phase06/cp66-model-results.json"

    performance_path = "evidence/phase06/cp67-catalogue-performance.json"

    control = load_verified_payload(control_path)
    model = load_verified_payload(model_path)
    performance = load_verified_payload(performance_path)

    control_records = tuple(restore_record(item) for item in control["records"])

    model_records = tuple(restore_record(item) for item in model["records"])

    performance_records = tuple(restore_record(item) for item in performance["records"])

    raw_control_path = "evidence/phase06/cp65-control-assurance.xml"

    raw_control = ingest_junit(
        raw_control_path,
        SOURCE_HASHES[raw_control_path],
    )

    approved = control_registry()

    observed_ids = {(item.classname, item.name) for item in raw_control.observations}

    if observed_ids != set(approved):
        raise ValueError("Control source registry mismatch.")

    expected_control_ids = {
        f"{item.classname}::{item.name}" for item in raw_control.observations
    }

    if expected_control_ids != {item.test_id for item in control_records}:
        raise ValueError("Control record identity mismatch.")

    if control["source_sha256"] != SOURCE_HASHES[raw_control_path]:
        raise ValueError("Control source checksum mismatch.")

    if summarize_rates(control_records) != control["metrics"]:
        raise ValueError("Control metric mismatch.")

    if summarize_rates(model_records) != model["metrics"]:
        raise ValueError("Simulation metric mismatch.")

    for source in (
        "evaluation/adef/performance.py",
        "evaluation/performance_tests/catalogue_benchmark.py",
    ):
        actual_hash = hashlib.sha256(Path(source).read_bytes()).hexdigest()

        if actual_hash != performance["source_sha256"][source]:
            raise ValueError("Benchmark source checksum mismatch.")

    performance_summary = verify_performance(
        performance["results"],
        performance_records,
    )

    records = functional.records + control_records + model_records + performance_records

    counts = Counter(record.evidence_type.value for record in records)

    expected_counts = {
        "FUNCTIONAL": 126,
        "CONTROL": 9,
        "SIMULATION": 10,
        "PERFORMANCE": 180,
    }

    if counts != expected_counts:
        raise ValueError("Evidence inventory mismatch.")

    metrics = summarize_rates(records)

    return {
        "report_schema_version": "1.0",
        "generation_baseline": generation_revision,
        "generation_source_state": "working_tree",
        "source_manifest": SOURCE_HASHES,
        "total_observations": len(records),
        "evidence_counts": dict(counts),
        "metrics": metrics,
        "conclusive_rates": conclusive_rates(records),
        "skipped": {
            "functional": list(functional.skipped_ids),
            "control": control["skipped_ids"],
        },
        "layer_contributions": model["contribution_summary"],
        "performance_summary": performance_summary,
        "limitations": list(REPORT_LIMITATIONS),
        "records": [record.to_dict() for record in records],
    }


def percentage_label(value):
    """Format an available percentage without inventing zeroes."""

    return "N/A" if value is None else f"{value:.2f}%"


def render_markdown(report):
    """Render a human-readable report from consolidated data."""

    lines = [
        "# SecureCommerce Lab - ADEF Evaluation Report",
        "",
        "## 1. Evidence Inventory",
        "",
        f"Total observations: {report['total_observations']}.",
        "",
        "| Evidence type | Observations |",
        "|---|---:|",
    ]

    for kind, count in report["evidence_counts"].items():
        lines.append(f"| {kind} | {count} |")

    lines.extend(
        [
            "| SECURITY | 0 |",
            "",
            "## 2. Quantitative Metrics",
            "",
            "| Metric | Numerator | Denominator | Result |",
            "|---|---:|---:|---:|",
        ]
    )

    for name, rate in report["metrics"].items():
        value = percentage_label(rate["percentage"])

        lines.append(
            f"| {name} | {rate['numerator']} | {rate['denominator']} | {value} |"
        )

    lines.extend(
        [
            "",
            "## 3. Synthetic Defense Layer Contributions",
            "",
            "| Model | Control | Individual | Combined | Gain (pp) |",
            "|---|---|---:|---:|---:|",
        ]
    )

    for row in report["layer_contributions"]:
        lines.append(
            f"| {row['model_id']} | "
            f"{row['individual_control']} | "
            f"{row['individual_percentage']:.2f}% | "
            f"{row['combined_percentage']:.2f}% | "
            f"{row['gain_percentage_points']:.2f} |"
        )

    lines.extend(
        [
            "",
            "## 4. Performance Evaluation",
            "",
            "| Workload | Reference median (ms) | Secured median (ms) | Overhead |",
            "|---|---:|---:|---:|",
        ]
    )

    for row in report["performance_summary"]:
        reference = row["reference"]["median"] / 1e6
        candidate = row["candidate"]["median"] / 1e6
        overhead = percentage_label(row["median_overhead_percentage"])

        lines.append(
            f"| {row['workload']} | {reference:.4f} | {candidate:.4f} | {overhead} |"
        )

    lines.extend(
        [
            "",
            "## 5. Limitations",
            "",
        ]
    )

    for limitation in report["limitations"]:
        lines.append(f"- {limitation}")

    lines.extend(
        [
            "",
            "## 6. Evidence Traceability",
            "",
            f"Generation baseline: {report['generation_baseline']}.",
            "",
            f"Generation source state: {report['generation_source_state']}.",
            "",
        ]
    )

    for path, checksum in report["source_manifest"].items():
        lines.extend(
            [
                f"- {path}",
                f"  SHA-256: {checksum}",
            ]
        )

    return "\n".join(lines) + "\n"
