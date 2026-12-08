"""SecureCommerce Lab baseline application."""

from apps.common.account import account
from apps.common.auth import auth
from apps.common.catalogue import create_catalogue_blueprint
from apps.common.factory import create_base_app
from apps.common.orders import create_orders_blueprint
from apps.common.reviews import reviews
from apps.common.shipping import shipping
from apps.vulnerable.catalogue import search_products
from apps.vulnerable.shipping_utility import resolve_tracking_input


def create_app(config: dict | None = None):
    """Create the baseline application instance."""

    app = create_base_app(
        __name__,
        "vulnerable",
        config,
    )

    app.register_blueprint(auth)
    app.register_blueprint(account)
    app.extensions["scl_tracking_resolver"] = resolve_tracking_input

    app.register_blueprint(shipping)
    app.register_blueprint(reviews)
    app.register_blueprint(create_orders_blueprint())
    app.register_blueprint(create_catalogue_blueprint(search_products))

    return app
