"""SecureCommerce Lab secured application."""

from apps.common.factory import create_base_app


def create_app(config: dict | None = None):
    """Create the secured application instance."""

    return create_base_app(
        __name__,
        "secured",
        config,
    )
