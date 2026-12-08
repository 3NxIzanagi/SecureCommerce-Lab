"""SecureCommerce Lab baseline application."""

from apps.common.factory import create_base_app


def create_app(config: dict | None = None):
    """Create the baseline application instance."""

    return create_base_app(
        __name__,
        "vulnerable",
        config,
    )
