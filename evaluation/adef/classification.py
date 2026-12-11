"""Classify documented regression evidence offline."""

from dataclasses import dataclass

from evaluation.adef.evidence import (
    EvidenceRecord,
    EvidenceType,
    Outcome,
)
from evaluation.adef.ingestion import (
    JUnitBatch,
    JUnitStatus,
)


@dataclass(frozen=True, slots=True)
class RegressionContext:
    """Explicit provenance supplied by the evidence producer."""

    run_id: str
    git_commit: str
    subject_revision: str
    source_state: str
    condition: str
    evidence_ref: str
    fixture_version: str | None
    limitations: tuple[str, ...]


@dataclass(frozen=True, slots=True)
class ClassifiedBatch:
    """Classified records and separately excluded observations."""

    records: tuple[EvidenceRecord, ...]
    skipped_ids: tuple[str, ...]


REGRESSION_OUTCOMES = {
    JUnitStatus.PASSED: Outcome.FUNCTIONAL_PASS,
    JUnitStatus.FAILED: Outcome.FUNCTIONAL_FAIL,
    JUnitStatus.ERROR: Outcome.ERROR,
}


def historical_phase05_subjects():
    """Return the reviewed CP-60D observation registry."""

    paired = {
        "test_account": (
            "test_anonymous_account_access",
            "test_account_display",
            "test_valid_email_update",
            "test_invalid_email",
            "test_duplicate_email",
            "test_same_email_update",
            "test_read_operations_preserve_state",
        ),
        "test_authentication": (
            "test_login_page",
            "test_valid_login",
            "test_invalid_credentials",
            "test_invalid_login_input",
            "test_logout",
            "test_logout_requires_post",
            "test_anonymous_logout",
            "test_stale_session",
        ),
        "test_catalogue": (
            "test_catalogue_listing",
            "test_case_insensitive_search",
            "test_description_and_category_search",
            "test_empty_search",
            "test_no_matching_products",
            "test_literal_search_characters",
            "test_search_length_limit",
            "test_product_detail",
            "test_missing_product",
            "test_apostrophe_handling",
        ),
        "test_orders": (
            "test_anonymous_order_access",
            "test_valid_order_placement",
            "test_invalid_quantity",
            "test_invalid_product_identifier",
            "test_missing_product",
            "test_order_history_ownership",
            "test_owned_order_detail",
            "test_missing_order",
            "test_quantity_boundaries",
            "test_order_transaction_rollback",
            "test_read_operations_preserve_state",
        ),
        "test_reviews": (
            "test_public_review_display",
            "test_valid_review_submission",
            "test_anonymous_submission",
            "test_invalid_rating",
            "test_invalid_content",
            "test_missing_product",
            "test_review_length_boundary",
        ),
        "test_shipping": (
            "test_anonymous_shipping_access",
            "test_shipping_form",
            "test_owned_shipment",
            "test_nonexistent_shipment",
            "test_invalid_tracking_format",
            "test_tracking_length_boundaries",
            "test_shipping_requires_get",
            "test_shipping_preserves_database",
            "test_new_order_shipment_integration",
        ),
    }

    shared = {
        "test_application_factory": (
            "test_factory_instances",
            "test_default_database_assignment",
            "test_configuration_isolation",
            "test_shared_template",
            "test_shared_static_assets",
            "test_health_ready",
            "test_health_failure",
            "test_missing_secret_key",
            "test_factory_does_not_bind_socket",
            "test_factory_preserves_database",
        ),
        "test_database": (
            "test_seed_record_counts",
            "test_database_integrity",
            "test_initial_logical_equivalence",
            "test_password_hashing",
            "test_crud_operations",
            "test_database_constraints",
            "test_foreign_key_enforcement",
            "test_database_independence",
            "test_database_reset",
            "test_prevent_accidental_overwrite",
        ),
    }

    prefix = "evaluation.functional_tests."
    registry = {}

    for module, names in paired.items():
        for name in names:
            for variant in ("vulnerable", "secured"):
                identity = (
                    prefix + module,
                    f"{name}[{variant}]",
                )
                registry[identity] = (
                    "application",
                    variant,
                )

    for name in (
        "test_legitimate_login_within_policy",
        "test_login_get_availability",
    ):
        identity = (
            prefix + "test_authentication",
            f"{name}[secured]",
        )
        registry[identity] = (
            "application",
            "secured",
        )

    for module, names in shared.items():
        for name in names:
            registry[(prefix + module, name)] = (
                "shared",
                "shared-infrastructure",
            )

    return registry


def classify_regression_batch(
    batch: JUnitBatch,
    approved_subjects,
    context: RegressionContext,
):
    """Classify only explicitly registered regression evidence."""

    identities = [(item.classname, item.name) for item in batch.observations]

    if len(identities) != len(set(identities)):
        raise ValueError("Duplicate observation identity.")

    if set(identities) != set(approved_subjects):
        raise ValueError("Observation registry mismatch.")

    records = []
    skipped = []

    for item in batch.observations:
        identity = (item.classname, item.name)
        test_id = f"{item.classname}::{item.name}"

        if item.status == JUnitStatus.SKIPPED:
            skipped.append(test_id)
            continue

        subject_kind, subject_id = approved_subjects[identity]

        outcome = REGRESSION_OUTCOMES[item.status]

        error_reason = None

        if outcome == Outcome.ERROR:
            error_reason = (
                "JUnit reports an execution error; "
                "the underlying cause is not established."
            )

        record = EvidenceRecord(
            run_id=context.run_id,
            test_id=test_id,
            evidence_type=EvidenceType.FUNCTIONAL,
            outcome=outcome,
            subject_kind=subject_kind,
            subject_id=subject_id,
            subject_revision=context.subject_revision,
            git_commit=context.git_commit,
            source_state=context.source_state,
            condition=context.condition,
            repetition=1,
            expected_outcome=("Recorded regression assertions are satisfied."),
            observed_outcome=(f"JUnit execution status: {item.status.value}."),
            evidence_ref=(f"{context.evidence_ref}#sha256={batch.sha256}"),
            fixture_version=context.fixture_version,
            duration=item.duration_seconds,
            duration_unit="s",
            limitations=context.limitations,
            error_reason=error_reason,
        )

        records.append(record)

    return ClassifiedBatch(
        records=tuple(records),
        skipped_ids=tuple(skipped),
    )
