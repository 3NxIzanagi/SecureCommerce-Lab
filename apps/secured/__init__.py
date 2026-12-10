"""SecureCommerce Lab secured application."""

from flask import abort, current_app, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from apps.common.account import (
    create_account_blueprint,
    enforce_account_csrf,
)
from apps.common.auth import auth
from apps.common.catalogue import create_catalogue_blueprint
from apps.common.factory import create_base_app
from apps.common.orders import create_orders_blueprint
from apps.common.reviews import reviews
from apps.common.security_logging import install_security_logging
from apps.common.shipping import shipping
from apps.common.throttling import AccountThrottle
from apps.secured.catalogue import search_products

CONTENT_SECURITY_POLICY = (
    "default-src 'self'; "
    "script-src 'self'; "
    "style-src 'self'; "
    "img-src 'self'; "
    "object-src 'none'; "
    "base-uri 'none'; "
    "frame-ancestors 'none'; "
    "form-action 'self';"
)


def apply_browser_security_headers(response):
    """Apply the secured application's browser security policy."""

    response.headers["Content-Security-Policy"] = CONTENT_SECURITY_POLICY

    return response


def enforce_secured_account_policy():
    """Verify the trusted origin and existing CSRF token."""

    trusted_origin = current_app.config["SCL_TRUSTED_ORIGIN"]
    origin = request.headers.get("Origin")

    if not origin or origin != trusted_origin:
        abort(400, description="Untrusted request origin.")

    enforce_account_csrf()


def create_app(config: dict | None = None):
    """Create the secured application instance."""

    app = create_base_app(
        __name__,
        "secured",
        config,
    )

    # Canonical trusted origin for the local laboratory.
    app.config["SCL_TRUSTED_ORIGIN"] = "http://127.0.0.1:5000"

    install_security_logging(app)

    app.after_request(apply_browser_security_headers)

    app.extensions["scl_account_throttle"] = AccountThrottle()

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

    app.register_blueprint(
        create_account_blueprint(
            csrf_policy=enforce_secured_account_policy,
        )
    )
    app.register_blueprint(shipping)
    app.register_blueprint(reviews)
    app.register_blueprint(create_orders_blueprint())
    app.register_blueprint(create_catalogue_blueprint(search_products))

    return app
