"""Configuration shared by the two application variants."""

import os
from pathlib import Path

from apps.common.database import DATABASE_PATHS


def build_config(variant: str) -> dict:
    """Return independent configuration for one variant."""

    if variant not in DATABASE_PATHS:
        raise ValueError("Unsupported application variant")

    prefix = f"SCL_{variant.upper()}"

    return {
        "APP_VARIANT": variant,
        "DATABASE_PATH": Path(
            os.environ.get(
                f"{prefix}_DATABASE_PATH",
                str(DATABASE_PATHS[variant]),
            )
        ),
        "SECRET_KEY": os.environ.get(f"{prefix}_SECRET_KEY"),
        "SESSION_COOKIE_NAME": f"scl_{variant}_session",
        "SESSION_COOKIE_HTTPONLY": True,
        "SESSION_COOKIE_SAMESITE": "Lax",
        "DEBUG": False,
        "TESTING": False,
    }
