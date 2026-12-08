"""Bounded command-interpretation model for the isolated SCL lab."""

from apps.common.shipping_utility import (
    MAX_TRACKING_LENGTH,
    valid_tracking_code,
)

LAB_SUFFIX = ";SCL_MARKER"
LAB_MARKER = "SCL_V03_MARKER"


def resolve_tracking_input(value: str) -> tuple[str, bool] | None:
    """Model a command boundary using one fixed, harmless marker."""

    if len(value) > MAX_TRACKING_LENGTH:
        return None

    if valid_tracking_code(value):
        return value, False

    if value.endswith(LAB_SUFFIX):
        tracking_code = value.removesuffix(LAB_SUFFIX)

        if valid_tracking_code(tracking_code):
            return tracking_code, True

    return None
