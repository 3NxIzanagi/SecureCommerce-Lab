"""Descriptive metrics for independently classified evidence."""

from collections import defaultdict

from evaluation.adef.evidence import (
    EvidenceRecord,
    EvidenceType,
    Outcome,
)


def record_key(record):
    """Identify one recorded observation."""

    return (
        record.run_id,
        record.test_id,
        record.repetition,
    )


def validate_batch(records, reviewed_security):
    """Reject duplicate identities and invalid review references."""

    if any(not isinstance(record, EvidenceRecord) for record in records):
        raise TypeError("Expected EvidenceRecord objects.")

    keys = [record_key(record) for record in records]

    if len(keys) != len(set(keys)):
        raise ValueError("Duplicate observation identity.")

    security_keys = {
        record_key(record)
        for record in records
        if record.evidence_type == EvidenceType.SECURITY
    }

    if not reviewed_security <= security_keys:
        raise ValueError("Invalid security review reference.")


def make_rate(numerator, denominator, excluded):
    """Return a rate with its explicit observation counts."""

    return {
        "numerator": numerator,
        "denominator": denominator,
        "percentage": (100.0 * numerator / denominator if denominator else None),
        "excluded": excluded,
    }


def outcome_rate(records, evidence_type, positive, negative, reviewed_security):
    """Calculate a rate from the appropriate evidence family."""

    numerator = 0
    denominator = 0

    excluded = {
        "error": 0,
        "inconclusive": 0,
        "not_reviewed": 0,
        "other_outcome": 0,
    }

    for record in records:
        if record.evidence_type != evidence_type:
            continue

        if (
            evidence_type == EvidenceType.SECURITY
            and record_key(record) not in reviewed_security
        ):
            excluded["not_reviewed"] += 1
            continue

        if record.outcome == Outcome.ERROR:
            excluded["error"] += 1

        elif record.outcome == Outcome.INCONCLUSIVE:
            excluded["inconclusive"] += 1

        elif record.outcome == positive:
            numerator += 1
            denominator += 1

        elif record.outcome == negative:
            denominator += 1

        else:
            excluded["other_outcome"] += 1

    return make_rate(
        numerator,
        denominator,
        excluded,
    )


RATE_DEFINITIONS = {
    "ASR": (
        EvidenceType.SECURITY,
        Outcome.ATTACK_SUCCEEDED,
        Outcome.ATTACK_PREVENTED,
    ),
    "APR": (
        EvidenceType.SECURITY,
        Outcome.ATTACK_PREVENTED,
        Outcome.ATTACK_SUCCEEDED,
    ),
    "FPR": (
        EvidenceType.SECURITY,
        Outcome.LEGITIMATE_BLOCKED,
        Outcome.LEGITIMATE_ALLOWED,
    ),
    "FTPR": (
        EvidenceType.FUNCTIONAL,
        Outcome.FUNCTIONAL_PASS,
        Outcome.FUNCTIONAL_FAIL,
    ),
    "CVPR": (
        EvidenceType.CONTROL,
        Outcome.CONTROL_PASS,
        Outcome.CONTROL_FAIL,
    ),
    "SOR": (
        EvidenceType.SIMULATION,
        Outcome.SIMULATION_MATCH,
        Outcome.SIMULATION_MISMATCH,
    ),
}


def summarize_rates(records, reviewed_security=()):
    """Calculate descriptive rates for the supplied batch.

    Security review references must be supplied separately.
    Schema validity alone does not establish eligibility.
    """

    records = tuple(records)
    reviewed = frozenset(reviewed_security)

    validate_batch(records, reviewed)

    return {
        name: outcome_rate(
            records,
            evidence_type,
            positive,
            negative,
            reviewed,
        )
        for name, (
            evidence_type,
            positive,
            negative,
        ) in RATE_DEFINITIONS.items()
    }


def conclusive_rates(records, reviewed_security=()):
    """Calculate CRR without mixing evaluation categories."""

    records = tuple(records)
    reviewed = frozenset(reviewed_security)

    validate_batch(records, reviewed)

    groups = defaultdict(list)

    for record in records:
        key = (
            record.evidence_type.value,
            record.subject_id,
            record.subject_revision,
            record.condition,
        )
        groups[key].append(record)

    results = []

    for key, group in sorted(groups.items()):
        numerator = 0
        denominator = 0

        excluded = {
            "not_reviewed": 0,
        }

        for record in group:
            if (
                record.evidence_type == EvidenceType.SECURITY
                and record_key(record) not in reviewed
            ):
                excluded["not_reviewed"] += 1
                continue

            denominator += 1

            if record.outcome not in {
                Outcome.ERROR,
                Outcome.INCONCLUSIVE,
            }:
                numerator += 1

        results.append(
            {
                "evidence_type": key[0],
                "subject_id": key[1],
                "subject_revision": key[2],
                "condition": key[3],
                **make_rate(
                    numerator,
                    denominator,
                    excluded,
                ),
            }
        )

    return results
