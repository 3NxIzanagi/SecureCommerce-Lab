"""Classify explicitly reviewed defensive component results."""

from evaluation.adef.classification import ClassifiedBatch
from evaluation.adef.evidence import (
    EvidenceRecord,
    EvidenceType,
    Outcome,
)
from evaluation.adef.ingestion import JUnitStatus

CONTROL_OUTCOMES = {
    JUnitStatus.PASSED: Outcome.CONTROL_PASS,
    JUnitStatus.FAILED: Outcome.CONTROL_FAIL,
    JUnitStatus.ERROR: Outcome.ERROR,
}


def control_registry():
    """Return the selected defensive assurance registry."""

    registry = {}
    prefix = "evaluation.security_tests."

    for identifier in ("DAT-01", "DAT-02", "DAT-03"):
        registry[
            (
                prefix + "test_data_protection",
                f"test_defensive_configuration[{identifier}]",
            )
        ] = (
            "shared",
            "sqlite-component",
            "T01",
            "SC-03",
            "SQLite defensive configuration readback",
        )

    module = prefix + "test_integrated_assurance"

    for query in ("USB-C", "O'Reilly"):
        registry[(module, f"test_parameterised_query_binding[{query}]")] = (
            "application",
            "secured",
            "T01",
            "SC-01",
            "Parameter binding at the mocked database interface",
        )

    for condition in ("configuration-error", "readback-mismatch"):
        registry[
            (
                module,
                f"test_database_configuration_failure_cleanup[{condition}]",
            )
        ] = (
            "shared",
            "sqlite-component",
            "T01",
            "SC-03",
            "Connection cleanup during configuration failure",
        )

    registry[
        (
            module,
            "test_logging_failure_preserves_response[POST-/fixture/login-303]",
        )
    ] = (
        "shared",
        "logging-fixture",
        "T06",
        "SC-18",
        "Authentication response preservation during logging failure",
    )

    registry[
        (
            module,
            "test_logging_failure_preserves_response[GET-/fixture/unavailable-404]",
        )
    ] = (
        "shared",
        "logging-fixture",
        "T05",
        "SC-15",
        "Access denial response preservation during logging failure",
    )

    return registry


def classify_control_batch(batch, registry, metadata):
    """Convert registered observations into control evidence."""

    identities = [(item.classname, item.name) for item in batch.observations]

    if len(identities) != len(set(identities)):
        raise ValueError("Duplicate observation identity.")

    if set(identities) != set(registry):
        raise ValueError("Control registry mismatch.")

    records = []
    skipped = []

    for item in batch.observations:
        identity = (item.classname, item.name)
        test_id = f"{item.classname}::{item.name}"

        if item.status == JUnitStatus.SKIPPED:
            skipped.append(test_id)
            continue

        kind, subject, threat, control, objective = registry[identity]
        outcome = CONTROL_OUTCOMES[item.status]

        records.append(
            EvidenceRecord(
                run_id=metadata.run_id,
                test_id=test_id,
                evidence_type=EvidenceType.CONTROL,
                outcome=outcome,
                subject_kind=kind,
                subject_id=subject,
                subject_revision=metadata.subject_revision,
                git_commit=metadata.git_commit,
                source_state=metadata.source_state,
                condition=metadata.condition,
                repetition=1,
                expected_outcome=objective,
                observed_outcome=f"JUnit status: {item.status.value}.",
                evidence_ref=(f"{metadata.evidence_ref}#sha256={batch.sha256}"),
                threat_ids=(threat,),
                control_ids=(control,),
                fixture_version=metadata.fixture_version,
                duration=item.duration_seconds,
                duration_unit="s",
                limitations=metadata.limitations,
                error_reason=(
                    "JUnit execution error; cause not established."
                    if outcome == Outcome.ERROR
                    else None
                ),
            )
        )

    return ClassifiedBatch(
        records=tuple(records),
        skipped_ids=tuple(skipped),
    )
