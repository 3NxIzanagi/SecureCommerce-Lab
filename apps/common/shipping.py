"""Customer shipment tracking and ownership verification."""

from flask import (
    Blueprint,
    abort,
    current_app,
    make_response,
    render_template,
    request,
)

from apps.common.auth import current_customer, login_required
from apps.common.authorization import (
    require_customer_scope,
    require_resource,
)
from apps.common.factory import get_db
from apps.common.shipping_utility import valid_tracking_code

shipping = Blueprint("shipping", __name__)


def find_owned_shipment(db, tracking_code, customer_id):
    """Retrieve a shipment belonging to the current customer."""

    customer_id = require_customer_scope(customer_id)

    return db.execute(
        """
        SELECT
            s.tracking_code,
            s.status AS shipment_status,
            o.id AS order_id,
            o.status AS order_status,
            o.quantity,
            p.name AS product_name
        FROM shipments AS s
        JOIN orders AS o ON o.id = s.order_id
        JOIN products AS p ON p.id = o.product_id
        WHERE s.tracking_code = ?
          AND o.user_id = ?
        """,
        (tracking_code, customer_id),
    ).fetchone()


@shipping.get("/shipping")
@login_required
def lookup():
    """Display the tracking form or an authorised shipment."""

    tracking_code = request.args.get("tracking_code")

    if tracking_code is None:
        response = make_response(
            render_template(
                "shipping.html",
                tracking_code="",
                shipment=None,
            )
        )

        response.headers["Cache-Control"] = "no-store"

        return response

    resolver = current_app.extensions.get("scl_tracking_resolver")

    if resolver is None:
        resolved = (
            (tracking_code, False) if valid_tracking_code(tracking_code) else None
        )
    else:
        resolved = resolver(tracking_code)

    if resolved is None:
        abort(400, description="Invalid tracking identifier.")

    tracking_code, simulated_marker = resolved

    customer = current_customer()

    shipment = find_owned_shipment(
        get_db(),
        tracking_code,
        customer["id"],
    )

    shipment = require_resource(shipment)

    response = make_response(
        render_template(
            "shipping.html",
            tracking_code=tracking_code,
            shipment=shipment,
        )
    )

    response.headers["Cache-Control"] = "no-store"

    if simulated_marker:
        response.headers["X-SCL-Simulated-Command"] = "SCL_V03_MARKER"

    return response
