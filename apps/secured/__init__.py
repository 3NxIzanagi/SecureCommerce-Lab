"""SecureCommerce Lab secured application."""

from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from apps.common.account import create_account_blueprint
from apps.common.auth import auth
from apps.common.catalogue import create_catalogue_blueprint
from apps.common.factory import create_base_app
from apps.common.orders import create_orders_blueprint
from apps.common.reviews import reviews
from apps.common.shipping import shipping
from apps.secured.catalogue import search_products


def create_app(config: dict | None = None):
    """Create the secured application instance."""

    app = create_base_app(
        __name__,
        "secured",
        config,
    )

    app.register_blueprint(auth)

    limiter = Limiter(
        key_func=get_remote_address,
        app=app,
        default_limits=[],
        storage_uri="memory://",
        strategy="fixed-window",
        headers_enabled=True,
    )

    app.view_functions["auth.login"] = limiter.limit(
        "10 per minute",
        methods=["POST"],
    )(app.view_functions["auth.login"])

    app.register_blueprint(create_account_blueprint())
    app.register_blueprint(shipping)
    app.register_blueprint(reviews)
    app.register_blueprint(create_orders_blueprint())
    app.register_blueprint(create_catalogue_blueprint(search_products))

    return app
