"""SecureCommerce Lab secured application."""

from apps.common.auth import auth
from apps.common.factory import create_base_app


def create_app(config: dict | None = None):
    """Create the secured application instance."""

    app = create_base_app(
        __name__,
        "secured",
        config,
    )

    app.register_blueprint(auth)

    return app
