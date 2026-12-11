"""Validated evidence records for offline ADEF processing."""

import math
import re
from dataclasses import asdict, dataclass, field
from enum import StrEnum


class EvidenceType(StrEnum):
    """Independent evidence categories."""

    FUNCTIONAL = "FUNCTIONAL"
    CONTROL = "CONTROL"
    SIMULATION = "SIMULATION"
    SECURITY = "SECURITY"
    PERFORMANCE = "PERFORMANCE"


class Outcome(StrEnum):
    """Outcome classifications from ADEF methodology v2.0."""

    ATTACK_SUCCEEDED = "ATTACK_SUCCEEDED"
    ATTACK_PREVENTED = "ATTACK_PREVENTED"
    LEGITIMATE_ALLOWED = "LEGITIMATE_ALLOWED"
    LEGITIMATE_BLOCKED = "LEGITIMATE_BLOCKED"
    FUNCTIONAL_PASS = "FUNCTIONAL_PASS"
    FUNCTIONAL_FAIL = "FUNCTIONAL_FAIL"
    PERFORMANCE_RECORDED = "PERFORMANCE_RECORDED"
    CONTROL_PASS = "CONTROL_PASS"
    CONTROL_FAIL = "CONTROL_FAIL"
    SIMULATION_MATCH = "SIMULATION_MATCH"
    SIMULATION_MISMATCH = "SIMULATION_MISMATCH"
    INCONCLUSIVE = "INCONCLUSIVE"
    ERROR = "ERROR"


OUTCOME_FAMILIES = {
    EvidenceType.FUNCTIONAL: frozenset(
        {
            Outcome.FUNCTIONAL_PASS,
            Outcome.FUNCTIONAL_FAIL,
        }
    ),
    EvidenceType.CONTROL: frozenset(
        {
            Outcome.CONTROL_PASS,
            Outcome.CONTROL_FAIL,
        }
    ),
    EvidenceType.SIMULATION: frozenset(
        {
            Outcome.SIMULATION_MATCH,
            Outcome.SIMULATION_MISMATCH,
        }
    ),
    EvidenceType.SECURITY: frozenset(
        {
            Outcome.ATTACK_SUCCEEDED,
            Outcome.ATTACK_PREVENTED,
            Outcome.LEGITIMATE_ALLOWED,
            Outcome.LEGITIMATE_BLOCKED,
        }
    ),
    EvidenceType.PERFORMANCE: frozenset(
        {
            Outcome.PERFORMANCE_RECORDED,
        }
    ),
}

COMMON_OUTCOMES = frozenset(
    {
        Outcome.INCONCLUSIVE,
        Outcome.ERROR,
    }
)

THREAT_IDS = frozenset(f"T{i:02d}" for i in (*range(1, 11), 12))

CONTROL_IDS = frozenset(f"SC-{i:02d}" for i in range(1, 19))

DURATION_UNITS = frozenset({"ns", "us", "ms", "s"})

SOURCE_STATES = frozenset(
    {
        "committed",
        "working_tree",
        "unknown",
    }
)

SUBJECT_KINDS = frozenset(
    {
        "application",
        "model",
        "shared",
    }
)


def require_text(name, value):
    """Reject missing or blank textual metadata."""

    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"Invalid {name}.")


def validate_identifiers(name, values, registry):
    """Validate an immutable collection of registry identifiers."""

    if not isinstance(values, tuple):
        raise TypeError(f"Invalid {name}.")

    if any(not isinstance(value, str) or value not in registry for value in values):
        raise ValueError(f"Invalid {name}.")

    if len(values) != len(set(values)):
        raise ValueError(f"Duplicate {name}.")


@dataclass(frozen=True, slots=True)
class EvidenceRecord:
    """An immutable, structurally validated observation."""

    run_id: str
    test_id: str

    evidence_type: EvidenceType
    outcome: Outcome

    subject_kind: str
    subject_id: str
    subject_revision: str

    git_commit: str
    source_state: str

    condition: str
    repetition: int

    expected_outcome: str
    observed_outcome: str
    evidence_ref: str

    threat_ids: tuple[str, ...] = ()
    control_ids: tuple[str, ...] = ()

    fixture_version: str | None = None

    duration: float | int | None = None
    duration_unit: str | None = None

    limitations: tuple[str, ...] = ()
    error_reason: str | None = None

    schema_version: str = field(
        default="1.0",
        init=False,
    )

    def __post_init__(self):
        """Validate record structure and internal consistency."""

        required_text = (
            "run_id",
            "test_id",
            "subject_kind",
            "subject_id",
            "subject_revision",
            "git_commit",
            "source_state",
            "condition",
            "expected_outcome",
            "observed_outcome",
            "evidence_ref",
        )

        for name in required_text:
            require_text(name, getattr(self, name))

        if not isinstance(self.evidence_type, EvidenceType):
            raise TypeError("Invalid evidence type.")

        if not isinstance(self.outcome, Outcome):
            raise TypeError("Invalid outcome.")

        allowed = OUTCOME_FAMILIES[self.evidence_type] | COMMON_OUTCOMES

        if self.outcome not in allowed:
            raise ValueError("Incompatible evidence outcome.")

        if self.subject_kind not in SUBJECT_KINDS:
            raise ValueError("Invalid subject kind.")

        if self.subject_kind == "application" and self.subject_id not in {
            "secured",
            "vulnerable",
        }:
            raise ValueError("Invalid application subject.")

        if not re.fullmatch(r"[0-9a-f]{40}", self.git_commit):
            raise ValueError("Invalid Git commit format.")

        if self.source_state not in SOURCE_STATES:
            raise ValueError("Invalid source state.")

        if type(self.repetition) is not int:
            raise ValueError("Invalid repetition.")

        if self.repetition < 1:
            raise ValueError("Invalid repetition.")

        validate_identifiers(
            "threat identifiers",
            self.threat_ids,
            THREAT_IDS,
        )

        validate_identifiers(
            "control identifiers",
            self.control_ids,
            CONTROL_IDS,
        )

        if not isinstance(self.limitations, tuple):
            raise TypeError("Invalid limitations.")

        for limitation in self.limitations:
            require_text("limitation", limitation)

        if self.fixture_version is not None:
            require_text(
                "fixture version",
                self.fixture_version,
            )

        if (
            self.source_state != "committed" or self.fixture_version is None
        ) and not self.limitations:
            raise ValueError("Uncertain provenance requires limitations.")

        if (self.duration is None) != (self.duration_unit is None):
            raise ValueError("Duration and unit must be supplied together.")

        if self.duration is not None:
            if type(self.duration) not in (int, float):
                raise ValueError("Invalid duration.")

            if isinstance(self.duration, float) and not math.isfinite(self.duration):
                raise ValueError("Invalid duration.")

            if self.duration < 0:
                raise ValueError("Invalid duration.")

            if self.duration_unit not in DURATION_UNITS:
                raise ValueError("Invalid duration unit.")

        if self.outcome == Outcome.PERFORMANCE_RECORDED and self.duration is None:
            raise ValueError("Performance outcome requires duration.")

        if self.error_reason is not None:
            require_text("error reason", self.error_reason)

        if self.outcome == Outcome.ERROR and self.error_reason is None:
            raise ValueError("Error outcome requires an error reason.")

        if (
            self.outcome == Outcome.INCONCLUSIVE
            and not self.limitations
            and self.error_reason is None
        ):
            raise ValueError("Inconclusive outcome requires explanation.")

    def to_dict(self):
        """Return a JSON-compatible representation."""

        result = asdict(self)

        result["evidence_type"] = self.evidence_type.value
        result["outcome"] = self.outcome.value

        for name in (
            "threat_ids",
            "control_ids",
            "limitations",
        ):
            result[name] = list(result[name])

        return result
