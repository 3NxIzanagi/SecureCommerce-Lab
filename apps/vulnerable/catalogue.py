"""Controlled SQL injection baseline for the local SCL lab."""

from apps.common.catalogue import PRODUCT_COLUMNS


def search_products(db, query):
    """Search products using the intentionally unsafe baseline."""

    # V01: Untrusted input is incorporated into SQL syntax.
    # This weakness is intentional for local academic evaluation.
    sql = f"""
        SELECT {PRODUCT_COLUMNS}
        FROM products
        WHERE instr(lower(name), lower('{query}')) > 0
           OR instr(lower(description), lower('{query}')) > 0
           OR instr(lower(category), lower('{query}')) > 0
        ORDER BY id
    """

    return db.execute(sql).fetchall()
