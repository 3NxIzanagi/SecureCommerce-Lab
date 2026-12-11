"""Read and validate local JUnit evidence without executing tests."""

import hashlib
import math
import re
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from enum import StrEnum
from pathlib import Path

MAX_XML_BYTES = 2 * 1024 * 1024


class JUnitStatus(StrEnum):
    """Neutral execution status, not a security outcome."""

    PASSED = "PASSED"
    FAILED = "FAILED"
    ERROR = "ERROR"
    SKIPPED = "SKIPPED"


@dataclass(frozen=True, slots=True)
class JUnitObservation:
    """One normalized JUnit test result."""

    classname: str
    name: str
    status: JUnitStatus
    duration_seconds: float


@dataclass(frozen=True, slots=True)
class JUnitBatch:
    """Validated observations and input integrity metadata."""

    sha256: str
    observations: tuple[JUnitObservation, ...]
    suite_duration_seconds: float

    def summary(self):
        """Count neutral execution statuses."""

        counts = {status.value: 0 for status in JUnitStatus}

        for observation in self.observations:
            counts[observation.status.value] += 1

        return counts


def read_identifier(element, attribute):
    """Read required bounded textual metadata."""

    value = element.get(attribute)

    if (
        value is None
        or not value.strip()
        or len(value) > 1024
        or any(ord(char) < 32 for char in value)
    ):
        raise ValueError(f"Invalid identifier: {attribute}.")

    return value


def read_duration(element):
    """Read a finite, non-negative duration in seconds."""

    value = element.get("time")

    if value is None:
        raise ValueError("Missing duration.")

    try:
        duration = float(value)
    except ValueError as exc:
        raise ValueError("Invalid duration.") from exc

    if not math.isfinite(duration) or duration < 0:
        raise ValueError("Invalid duration.")

    return duration


def read_count(element, attribute):
    """Read a required non-negative integer count."""

    value = element.get(attribute)

    if value is None or not re.fullmatch(r"[0-9]{1,9}", value):
        raise ValueError(f"Invalid suite count: {attribute}.")

    return int(value)


def read_status(case):
    """Identify the recorded execution status."""

    result_elements = [
        child.tag
        for child in case
        if child.tag
        in {
            "failure",
            "error",
            "skipped",
        }
    ]

    if len(result_elements) > 1:
        raise ValueError("Conflicting testcase result elements.")

    if not result_elements:
        return JUnitStatus.PASSED

    mapping = {
        "failure": JUnitStatus.FAILED,
        "error": JUnitStatus.ERROR,
        "skipped": JUnitStatus.SKIPPED,
    }

    return mapping[result_elements[0]]


def ingest_junit(path, expected_sha256):
    """Validate one explicitly selected local JUnit file."""

    if not isinstance(expected_sha256, str):
        raise TypeError("Invalid expected checksum type.")

    if not re.fullmatch(r"[0-9a-f]{64}", expected_sha256):
        raise ValueError("Invalid expected checksum.")

    path = Path(path)

    if not path.is_file():
        raise ValueError("Evidence file unavailable.")

    with path.open("rb") as stream:
        raw = stream.read(MAX_XML_BYTES + 1)

    if len(raw) > MAX_XML_BYTES:
        raise ValueError("Evidence file exceeds size limit.")

    digest = hashlib.sha256(raw).hexdigest()

    if digest != expected_sha256:
        raise ValueError("Evidence checksum mismatch.")

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValueError("Evidence must use UTF-8.") from exc

    # Restrict parsing to bounded local UTF-8 evidence.
    # Document type and entity declarations are not supported.
    upper = text.upper()

    if "<!DOCTYPE" in upper or "<!ENTITY" in upper or "\x00" in text:
        raise ValueError("Unsupported XML declaration.")

    try:
        root = ET.fromstring(text)
    except ET.ParseError as exc:
        raise ValueError("Malformed JUnit XML.") from exc

    if root.tag == "testsuite":
        suite = root

    elif root.tag == "testsuites":
        suites = list(root)

        if len(suites) != 1 or suites[0].tag != "testsuite":
            raise ValueError("Exactly one test suite is required.")

        suite = suites[0]

    else:
        raise ValueError("Unsupported JUnit root.")

    cases = suite.findall("testcase")
    observations = []
    identifiers = set()

    for case in cases:
        classname = read_identifier(case, "classname")
        name = read_identifier(case, "name")

        identity = (classname, name)

        if identity in identifiers:
            raise ValueError("Duplicate testcase identifier.")

        identifiers.add(identity)

        observations.append(
            JUnitObservation(
                classname=classname,
                name=name,
                status=read_status(case),
                duration_seconds=read_duration(case),
            )
        )

    batch = JUnitBatch(
        sha256=digest,
        observations=tuple(observations),
        suite_duration_seconds=read_duration(suite),
    )

    counts = batch.summary()

    expected_counts = {
        "tests": len(observations),
        "failures": counts["FAILED"],
        "errors": counts["ERROR"],
        "skipped": counts["SKIPPED"],
    }

    for attribute, expected in expected_counts.items():
        if read_count(suite, attribute) != expected:
            raise ValueError(f"Suite count mismatch: {attribute}.")

    return batch
