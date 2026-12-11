"""Reproduce descriptive latency distribution figures from CP-67 evidence."""

import csv
import hashlib
import json
import math
import statistics
from pathlib import Path

from matplotlib import __version__ as matplotlib_version
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.figure import Figure

SOURCE = Path("evidence/phase06/cp67-catalogue-performance.json")
SOURCE_SHA256 = "f539655f823870244a5f380805b7f7b12a8aef2368b68f21bac3c4de34a02d90"
OUTPUT = Path("evidence/quality/cp73f-performance")
WORKLOADS = (
    "catalogue-listing",
    "normal-product-search",
    "product-detail",
)


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write_csv(path, rows):
    with path.open("x", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    raw = SOURCE.read_bytes()
    assert hashlib.sha256(raw).hexdigest() == SOURCE_SHA256

    results = json.loads(raw)["results"]

    assert tuple(row["workload"] for row in results) == WORKLOADS

    rows, comparisons, boxes = [], [], []

    for result in results:
        pair = []

        for variant in ("reference", "candidate"):
            samples = result["samples"][variant]

            assert len(samples) == 30
            assert all(type(value) is int and value >= 0 for value in samples)

            ordered = sorted(samples)

            q1, median, q3 = statistics.quantiles(ordered, n=4, method="inclusive")

            iqr = q3 - q1
            p95 = ordered[math.ceil(0.95 * len(ordered)) - 1]

            expected = result["statistics"][variant]

            for key, value in {
                "count": len(samples),
                "minimum": min(samples),
                "maximum": max(samples),
                "mean": statistics.mean(samples),
                "median": median,
                "standard_deviation": statistics.stdev(samples),
                "p95": p95,
            }.items():
                assert math.isclose(value, expected[key], rel_tol=1e-12)

            row = {
                "workload": result["workload"],
                "variant": ("secured" if variant == "candidate" else variant),
                "n": len(samples),
                "q1_ms": q1 / 1e6,
                "median_ms": median / 1e6,
                "q3_ms": q3 / 1e6,
                "iqr_ms": iqr / 1e6,
                "minimum_ms": min(samples) / 1e6,
                "maximum_ms": max(samples) / 1e6,
                "p95_ms": p95 / 1e6,
            }

            rows.append(row)
            pair.append(row)

            lower = q1 - 1.5 * iqr
            upper = q3 + 1.5 * iqr

            inside = [value for value in ordered if lower <= value <= upper]

            boxes.append(
                {
                    "q1": q1 / 1e6,
                    "med": median / 1e6,
                    "q3": q3 / 1e6,
                    "whislo": min(inside) / 1e6,
                    "whishi": max(inside) / 1e6,
                    "fliers": [
                        value / 1e6 for value in ordered if not lower <= value <= upper
                    ],
                }
            )

        baseline, secured = pair

        median_overhead = 100 * (secured["median_ms"] / baseline["median_ms"] - 1)

        assert math.isclose(
            median_overhead,
            result["statistics"]["median_overhead_percentage"],
            rel_tol=1e-12,
        )

        comparisons.append(
            {
                "workload": result["workload"],
                "median_overhead_percent": median_overhead,
                "p95_overhead_percent": 100
                * (secured["p95_ms"] / baseline["p95_ms"] - 1),
                "p95_absolute_increase_ms": (secured["p95_ms"] - baseline["p95_ms"]),
            }
        )

    assert len(rows) == 6
    assert sum(row["n"] for row in rows) == 180

    OUTPUT.mkdir(parents=True, exist_ok=False)

    write_csv(OUTPUT / "latency-distribution.csv", rows)
    write_csv(OUTPUT / "latency-comparison.csv", comparisons)

    figure = Figure(figsize=(9.2, 5.5))
    FigureCanvasAgg(figure)

    axis = figure.subplots()

    positions = [1, 2, 4, 5, 7, 8]

    axis.bxp(
        boxes,
        positions=positions,
        widths=0.66,
        showfliers=True,
    )

    axis.set_xticks(
        positions,
        ["Reference", "Secured"] * 3,
    )

    for center, label in zip(
        [1.5, 4.5, 7.5],
        [
            "Catalogue listing",
            "Product search",
            "Product detail",
        ],
        strict=True,
    ):
        axis.text(
            center,
            -0.14,
            label,
            ha="center",
            va="top",
            transform=axis.get_xaxis_transform(),
        )

    axis.set_ylabel("In-process latency (ms)")
    axis.set_title("Catalogue Latency Distributions")
    axis.set_ylim(bottom=0)
    axis.grid(axis="y", alpha=0.2)

    figure.text(
        0.5,
        0.025,
        "30 measurements per variant/workload; one sequential VM run.\n"
        "Boxes: Q1-Q3; center: median; whiskers: 1.5 x IQR; "
        "points: retained outliers.",
        ha="center",
        fontsize=9,
    )

    figure.subplots_adjust(bottom=0.24, top=0.90, left=0.10, right=0.97)

    figure.savefig(
        OUTPUT / "latency-distribution.png",
        dpi=300,
    )

    manifest = {
        "source": str(SOURCE),
        "source_sha256": SOURCE_SHA256,
        "analysis_script_sha256": sha256(Path(__file__)),
        "matplotlib_version": matplotlib_version,
        "observations": 180,
        "new_measurements": 0,
        "quartile_method": "inclusive linear interpolation",
        "p95_method": "nearest rank",
        "limitations": (
            "One sequential in-process VM benchmark; no inferential claims."
        ),
        "artifacts": {str(path): sha256(path) for path in sorted(OUTPUT.iterdir())},
    }

    with (OUTPUT / "manifest.json").open("x", encoding="utf-8") as stream:
        json.dump(manifest, stream, indent=2, allow_nan=False)
        stream.write("\n")

    for row in comparisons:
        print(row)

    print("PASS: 180 historical samples reconciled; 0 new measurements")


if __name__ == "__main__":
    main()
