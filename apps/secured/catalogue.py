"""Parameterised product search for the secured application."""

from apps.common.catalogue import PRODUCT_COLUMNS


def search_products(db, query):
    """Search products without treating input as SQL syntax."""

    # SC-01: Bind user input as data rather than SQL syntax.
    sql = f"""
        SELECT {PRODUCT_COLUMNS}
        FROM products
        WHERE instr(lower(name), lower(?)) > 0
           OR instr(lower(description), lower(?)) > 0
           OR instr(lower(category), lower(?)) > 0
        ORDER BY id
    """

    return db.execute(
        sql,
        (query, query, query),
    ).fetchall()
