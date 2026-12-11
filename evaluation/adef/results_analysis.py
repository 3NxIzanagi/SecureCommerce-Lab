"""Analyze verified local evaluation evidence and generate figures."""

import csv
import hashlib
import json
from collections import Counter
from copy import deepcopy
from pathlib import Path

from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

from evaluation.adef.evidence import CONTROL_IDS
from evaluation.adef.extended_control import build_extended_report
from evaluation.adef.metrics import summarize_rates
from evaluation.adef.reporting import (
    SOURCE_HASHES,
    read_verified,
    restore_record,
)

PREVIOUS_REPORT = "evidence/phase06/cp68-adef-report.json"
RAW_CONTROL = "evidence/phase07/cp70-control-assurance.xml"
OLD_CONTROL = "evidence/phase07/cp70-control-records.json"
CORRECTED_CONTROL = "evidence/phase07/cp70r-control-records.json"
OUTPUT = Path("evidence/phase07/cp71-results")

REFERENCE_HASHES = {
    **SOURCE_HASHES,
    PREVIOUS_REPORT: "26eb495d7b1f76d1f86c820496b4d7b6aa9e8855df32aaf293914b2a9f1ce252",
    "evidence/phase06/cp68-adef-report.md": "65e89cbf7e24e3d30343cb658e4a54b55926801d69a38f70863c8e5d234ea2f3",
    RAW_CONTROL: "7b051d3b6c888e4ba999dcbb30cc897a7a1488d6314d3d98ed00ed2b23524a43",
    OLD_CONTROL: "26bcef288a436dea6424b137d8e2be6bb3083d3194f8845d842028038c0270fa",
}


def write_json(path, payload):
    """Write a new strict JSON artifact without overwriting evidence."""

    with Path(path).open("x", encoding="utf-8") as stream:
        json.dump(payload, stream, indent=2, allow_nan=False)
        stream.write("\n")


def load_source(path):
    """Read a known verified JSON artifact."""

    return json.loads(read_verified(path, REFERENCE_HASHES[path]))


def correct_mapping(revision):
    """Reclassify existing observations without rerunning tests."""

    original = load_source(OLD_CONTROL)

    corrected = build_extended_report(
        RAW_CONTROL,
        REFERENCE_HASHES[RAW_CONTROL],
        revision,
    )

    expected = deepcopy(original)
    changed = 0

    for record in expected["records"]:
        if record["test_id"].startswith(
            "evaluation.security_tests.test_authorization::"
        ):
            if record["control_ids"] != ["SC-15"]:
                raise ValueError("Unexpected original mapping.")

            record["control_ids"] = ["SC-14"]
            changed += 1

    if changed != 10:
        raise ValueError("Unexpected correction count.")

    if expected != corrected:
        raise ValueError("Unexpected evidence modification.")

    corrected["correction"] = {
        "supersedes": OLD_CONTROL,
        "original_sha256": REFERENCE_HASHES[OLD_CONTROL],
        "corrected_observations": changed,
        "previous_control": "SC-15",
        "corrected_control": "SC-14",
        "new_measurements": 0,
        "original_provenance_preserved": True,
    }

    return corrected


def write_csv(path, rows):
    """Export tabular results without rounding source values."""

    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(
            stream,
            fieldnames=list(rows[0]),
        )
        writer.writeheader()
        writer.writerows(rows)


def control_figure(rows):
    """Plot imported evidence counts, not control effectiveness."""

    figure = Figure(figsize=(9, 6.5))
    FigureCanvasAgg(figure)

    axis = figure.subplots()

    names = [row["control_id"] for row in rows]
    counts = [row["observations"] for row in rows]

    axis.barh(names, counts, color="#287D8E")
    axis.invert_yaxis()
    axis.set_title("Imported Defensive Control Evidence")
    axis.set_xlabel("Selected component observations")
    axis.set_xlim(0, max(counts) + 2)
    axis.grid(axis="x", alpha=0.2)
    axis.set_axisbelow(True)

    for index, count in enumerate(counts):
        axis.text(count + 0.1, index, str(count), va="center")

    figure.text(
        0.5,
        0.01,
        "Zero observations indicate missing imported evidence, not failed controls.",
        ha="center",
        fontsize=9,
    )

    figure.tight_layout(rect=(0, 0.04, 1, 1))

    figure.savefig(
        OUTPUT / "control-coverage.png",
        dpi=300,
    )


def performance_figure(results):
    """Plot measured median latency for equivalent workloads."""

    figure = Figure(figsize=(9, 5.5))
    FigureCanvasAgg(figure)

    axis = figure.subplots()

    positions = list(range(len(results)))
    width = 0.34

    reference = [row["reference"]["median"] / 1e6 for row in results]

    secured = [row["candidate"]["median"] / 1e6 for row in results]

    left = axis.bar(
        [value - width / 2 for value in positions],
        reference,
        width,
        label="Reference",
        color="#8A9BA8",
    )

    right = axis.bar(
        [value + width / 2 for value in positions],
        secured,
        width,
        label="Secured",
        color="#287D8E",
    )

    axis.bar_label(left, fmt="%.3f", padding=3)
    axis.bar_label(right, fmt="%.3f", padding=3)

    axis.set_xticks(
        positions,
        [row["workload"].replace("-", "\n") for row in results],
    )

    axis.set_title("Median In-Process Catalogue Latency")
    axis.set_ylabel("Latency (ms)")
    axis.set_ylim(0, max(reference + secured) * 1.25)
    axis.legend(loc="upper right")
    axis.grid(axis="y", alpha=0.2)
    axis.set_axisbelow(True)

    figure.text(
        0.5,
        0.01,
        "30 measured repetitions per variant per workload; one VM benchmark.",
        ha="center",
        fontsize=9,
    )

    figure.tight_layout(rect=(0, 0.04, 1, 1))

    figure.savefig(
        OUTPUT / "performance.png",
        dpi=300,
    )


def generate_analysis(revision):
    """Reconcile original evidence and export descriptive results."""

    for path, checksum in REFERENCE_HASHES.items():
        read_verified(path, checksum)

    previous = load_source(PREVIOUS_REPORT)
    corrected = correct_mapping(revision)

    records = tuple(
        restore_record(item) for item in previous["records"] + corrected["records"]
    )

    evidence_counts = Counter(record.evidence_type.value for record in records)

    control_records = [
        record for record in records if record.evidence_type.value == "CONTROL"
    ]

    control_counts = Counter(
        control for record in control_records for control in record.control_ids
    )

    expected_counts = {
        "SC-01": 2,
        "SC-03": 5,
        "SC-05": 6,
        "SC-06": 2,
        "SC-11": 2,
        "SC-12": 5,
        "SC-14": 10,
        "SC-15": 1,
        "SC-18": 1,
    }

    if control_counts != expected_counts:
        raise ValueError("Corrected control counts mismatch.")

    if len({r.test_id for r in control_records}) != 34:
        raise ValueError("Duplicate control test identities.")

    if evidence_counts != {
        "FUNCTIONAL": 126,
        "CONTROL": 34,
        "SIMULATION": 10,
        "PERFORMANCE": 180,
    }:
        raise ValueError("Unexpected evidence inventory.")

    rates = summarize_rates(records)

    for metric, count in (
        ("FTPR", 126),
        ("CVPR", 34),
        ("SOR", 10),
    ):
        rate = rates[metric]

        if (
            rate["numerator"] != count
            or rate["denominator"] != count
            or rate["percentage"] != 100.0
        ):
            raise ValueError("Unexpected descriptive metric.")

    for metric in ("ASR", "APR", "FPR"):
        if rates[metric]["percentage"] is not None:
            raise ValueError("Unexpected empirical metric.")

    control_rows = [
        {
            "control_id": control,
            "observations": control_counts[control],
        }
        for control in sorted(CONTROL_IDS)
    ]

    performance = previous["performance_summary"]

    performance_rows = []

    for row in performance:
        for label in ("reference", "candidate"):
            stats = row[label]

            performance_rows.append(
                {
                    "workload": row["workload"],
                    "variant": label,
                    "samples": stats["count"],
                    "mean_ms": stats["mean"] / 1e6,
                    "median_ms": stats["median"] / 1e6,
                    "p95_ms": stats["p95"] / 1e6,
                    "sd_ms": stats["standard_deviation"] / 1e6,
                    "median_overhead_percent": (
                        row["median_overhead_percentage"]
                        if label == "candidate"
                        else ""
                    ),
                }
            )

    write_json(CORRECTED_CONTROL, corrected)

    OUTPUT.mkdir(parents=True, exist_ok=False)

    corrected_hash = hashlib.sha256(Path(CORRECTED_CONTROL).read_bytes()).hexdigest()

    analysis = {
        "total_observations": len(records),
        "evidence_counts": dict(evidence_counts),
        "control_counts": dict(control_counts),
        "represented_control_identifiers": len(control_counts),
        "control_identifier_inventory": len(CONTROL_IDS),
        "imported_control_cases": len(control_records),
        "control_case_inventory": 62,
        "metrics": rates,
        "performance": performance_rows,
        "layer_contributions": previous["layer_contributions"],
        "source_manifest": {
            **REFERENCE_HASHES,
            CORRECTED_CONTROL: corrected_hash,
        },
        "limitations": [
            "Selected observations from multiple historical revisions.",
            "Control representation is not a measure of security effectiveness.",
            "Synthetic property coverage is not causal defense effectiveness.",
            "Performance data describe one sequential in-process VM benchmark.",
            "No empirical attack outcome evidence is available.",
        ],
    }

    write_json(OUTPUT / "analysis.json", analysis)

    write_csv(OUTPUT / "control-coverage.csv", control_rows)
    write_csv(OUTPUT / "performance.csv", performance_rows)

    control_figure(control_rows)
    performance_figure(performance)

    print("Corrected observations:", 10)
    print("New measurements from correction:", 0)
    print("Total observations:", len(records))
    print("Control distribution:", dict(control_counts))
    print("Control case coverage:", "34/62")
    print("Control identifier representation:", "9/18")

    for metric, rate in rates.items():
        print(metric, rate["percentage"])

    return analysis
