"""Offline analysis of declared protective property coverage."""

from evaluation.adef.evidence import (
    EvidenceRecord,
    EvidenceType,
    Outcome,
)

MODEL_PROPERTIES = {
    "ABL-01": {
        "SC-04": "output-encoding",
        "SC-05": "content-security-policy",
    },
    "ABL-02": {
        "SC-10": "token-validation",
        "SC-11": "cookie-policy",
        "SC-12": "origin-validation",
    },
    "ABL-03": {
        "SC-16": "rate-limit-policy",
        "SC-17": "account-throttle-policy",
    },
}

MODEL_THREATS = {
    "ABL-01": "T02",
    "ABL-02": "T04",
    "ABL-03": "T06",
}

MODEL_VERSION = "synthetic-property-coverage-v1"

MODEL_LIMITATIONS = (
    "Abstract property coverage model only.",
    "Properties are equally weighted by construction.",
    "No application security controls were modified.",
    "Property coverage does not establish attack prevention.",
    "No empirical interaction or causal effect is inferred.",
)


def property_coverage(model_id, selected_controls):
    """Calculate coverage within a declared synthetic model."""

    properties = MODEL_PROPERTIES[model_id]
    selected = tuple(selected_controls)

    if len(selected) != len(set(selected)):
        raise ValueError("Duplicate model control.")

    if not set(selected) <= set(properties):
        raise ValueError("Unknown model control.")

    covered = {properties[control] for control in selected}

    required = set(properties.values())

    return {
        "model_id": model_id,
        "controls": list(selected),
        "covered_properties": sorted(covered),
        "required_properties": sorted(required),
        "numerator": len(covered),
        "denominator": len(required),
        "percentage": (100.0 * len(covered) / len(required)),
    }


SCENARIOS = (
    ("ABL-01", ("SC-04",), ("output-encoding",)),
    ("ABL-01", ("SC-05",), ("content-security-policy",)),
    (
        "ABL-01",
        ("SC-04", "SC-05"),
        ("output-encoding", "content-security-policy"),
    ),
    ("ABL-02", ("SC-10",), ("token-validation",)),
    ("ABL-02", ("SC-11",), ("cookie-policy",)),
    ("ABL-02", ("SC-12",), ("origin-validation",)),
    (
        "ABL-02",
        ("SC-10", "SC-11", "SC-12"),
        ("token-validation", "cookie-policy", "origin-validation"),
    ),
    ("ABL-03", ("SC-16",), ("rate-limit-policy",)),
    ("ABL-03", ("SC-17",), ("account-throttle-policy",)),
    (
        "ABL-03",
        ("SC-16", "SC-17"),
        ("rate-limit-policy", "account-throttle-policy"),
    ),
)


def evaluate_models(run_id, git_commit):
    """Evaluate fixed model scenarios and retain explicit limitations."""

    results = []
    records = []

    for model_id, controls, expected in SCENARIOS:
        result = property_coverage(model_id, controls)

        combined = len(controls) == len(MODEL_PROPERTIES[model_id])

        condition = "combined" if combined else f"individual-{controls[0]}"

        matched = result["covered_properties"] == sorted(expected)

        result["condition"] = condition
        result["matched_expected"] = matched
        results.append(result)

        records.append(
            EvidenceRecord(
                run_id=run_id,
                test_id=f"{model_id}-{condition}",
                evidence_type=EvidenceType.SIMULATION,
                outcome=(
                    Outcome.SIMULATION_MATCH if matched else Outcome.SIMULATION_MISMATCH
                ),
                subject_kind="model",
                subject_id=model_id,
                subject_revision=MODEL_VERSION,
                git_commit=git_commit,
                source_state="working_tree",
                condition=condition,
                repetition=1,
                expected_outcome=", ".join(sorted(expected)),
                observed_outcome=", ".join(result["covered_properties"]),
                evidence_ref=(
                    f"evaluation/adef/layer_analysis.py#{model_id}-{condition}"
                ),
                threat_ids=(MODEL_THREATS[model_id],),
                control_ids=controls,
                fixture_version=MODEL_VERSION,
                limitations=MODEL_LIMITATIONS,
            )
        )

    return results, tuple(records)


def contribution_summary(results):
    """Compare combined and individual model property coverage."""

    summary = []

    for model_id in MODEL_PROPERTIES:
        group = [row for row in results if row["model_id"] == model_id]

        combined = next(row for row in group if row["condition"] == "combined")

        for row in group:
            if row["condition"] == "combined":
                continue

            summary.append(
                {
                    "model_id": model_id,
                    "individual_control": row["controls"][0],
                    "individual_percentage": row["percentage"],
                    "combined_percentage": combined["percentage"],
                    "gain_percentage_points": (
                        combined["percentage"] - row["percentage"]
                    ),
                }
            )

    return summary
