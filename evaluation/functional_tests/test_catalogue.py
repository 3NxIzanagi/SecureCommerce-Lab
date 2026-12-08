"""Product catalogue functional regression tests."""

import secrets
import sqlite3
from contextlib import closing

import pytest

from apps.common.database import SCHEMA_PATH
from apps.secured import create_app as create_secured
from apps.vulnerable import create_app as create_vulnerable

FACTORIES = {
    "vulnerable": create_vulnerable,
    "secured": create_secured,
}


@pytest.fixture(params=["vulnerable", "secured"])
def catalogue_app(request, tmp_path):
    variant = request.param
    path = tmp_path / f"{variant}.db"

    products = [
        (
            1,
            "Wireless Mouse",
            "Compact pointing device",
            250000,
            "Peripherals",
        ),
        (
            2,
            "USB-C Hub",
            "Multiport adapter",
            450000,
            "Connectivity",
        ),
        (
            3,
            "Keyboard 100%_Size",
            "Full-size mechanical keyboard",
            850000,
            "Peripherals",
        ),
    ]

    with closing(sqlite3.connect(path)) as db:
        db.executescript(SCHEMA_PATH.read_text())

        db.executemany(
            """
            INSERT INTO products (
                id, name, description, price_vnd, category
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            products,
        )

        db.commit()

    return FACTORIES[variant](
        {
            "TESTING": True,
            "SECRET_KEY": secrets.token_hex(32),
            "DATABASE_PATH": path,
        }
    )


def search(client, query):
    return client.get(
        "/products/search",
        query_string={"q": query},
    )


def test_catalogue_listing(catalogue_app):
    """CAT-01: Public catalogue displays all products."""

    response = catalogue_app.test_client().get("/products")

    assert response.status_code == 200
    assert b"Wireless Mouse" in response.data
    assert b"USB-C Hub" in response.data
    assert b"Keyboard 100%_Size" in response.data


def test_case_insensitive_search(catalogue_app):
    """CAT-02: Search ignores ASCII letter case."""

    response = search(
        catalogue_app.test_client(),
        "wIrElEsS",
    )

    assert response.status_code == 200
    assert b"Wireless Mouse" in response.data
    assert b"USB-C Hub" not in response.data


def test_description_and_category_search(catalogue_app):
    """CAT-03: Search covers all specified fields."""

    client = catalogue_app.test_client()

    response = search(client, "multiport")

    assert response.status_code == 200
    assert b"USB-C Hub" in response.data

    response = search(client, "Peripherals")

    assert response.status_code == 200
    assert b"Wireless Mouse" in response.data
    assert b"Keyboard 100%_Size" in response.data
    assert b"USB-C Hub" not in response.data


def test_empty_search(catalogue_app):
    """CAT-04: Empty search returns the catalogue."""

    client = catalogue_app.test_client()

    for response in (
        search(client, ""),
        client.get("/products/search"),
    ):
        assert response.status_code == 200
        assert b"3 product(s) found" in response.data


def test_no_matching_products(catalogue_app):
    """CAT-05: No matches return a valid empty result."""

    response = search(
        catalogue_app.test_client(),
        "nonexistentproduct",
    )

    assert response.status_code == 200
    assert b"No matching products found." in response.data


def test_literal_search_characters(catalogue_app):
    """CAT-06: Percent and underscore are literal characters."""

    client = catalogue_app.test_client()

    for query in ("%", "_"):
        response = search(client, query)

        assert response.status_code == 200
        assert b"Keyboard 100%_Size" in response.data
        assert b"Wireless Mouse" not in response.data
        assert b"USB-C Hub" not in response.data


def test_search_length_limit(catalogue_app):
    """CAT-07: Search input follows the length contract."""

    client = catalogue_app.test_client()

    assert search(client, "x" * 120).status_code == 200
    assert search(client, "x" * 121).status_code == 400


def test_product_detail(catalogue_app):
    """CAT-08: Existing product details are accessible."""

    response = catalogue_app.test_client().get("/products/1")

    assert response.status_code == 200
    assert b"Wireless Mouse" in response.data
    assert b"250,000 VND" in response.data


def test_missing_product(catalogue_app):
    """CAT-09: Unknown products return HTTP 404."""

    response = catalogue_app.test_client().get("/products/99999")

    assert response.status_code == 404


def test_apostrophe_handling(catalogue_app):
    """CAT-10: Characterise a known baseline limitation."""

    response = search(
        catalogue_app.test_client(),
        "customer's mouse",
    )

    if catalogue_app.config["APP_VARIANT"] == "vulnerable":
        assert response.status_code == 500
        assert b"Product search is unavailable." in response.data
    else:
        assert response.status_code == 200
        assert b"No matching products found." in response.data
