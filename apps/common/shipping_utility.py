"""Native Python processing for synthetic tracking identifiers."""

import re

MAX_TRACKING_LENGTH = 32

TRACKING_PATTERN = re.compile(
    r"SCL-[0-9]+"
)


def valid_tracking_code(value: str) -> bool:
    """Check the tracking identifier against its allowlist."""

    return (
        1 <= len(value) <= MAX_TRACKING_LENGTH
        and TRACKING_PATTERN.fullmatch(value) is not None
    )
