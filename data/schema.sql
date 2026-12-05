-- SecureCommerce Lab
-- Shared database schema
-- Schema version: 1

PRAGMA foreign_keys = ON;

BEGIN TRANSACTION;

CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username TEXT NOT NULL COLLATE NOCASE UNIQUE,
    password_hash TEXT NOT NULL,
    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
    created_at TEXT NOT NULL,

    CHECK (length(username) BETWEEN 3 AND 32)
) STRICT;


CREATE TABLE products (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    price_vnd INTEGER NOT NULL,
    category TEXT NOT NULL,

    CHECK (price_vnd > 0)
) STRICT;


CREATE TABLE reviews (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    rating INTEGER NOT NULL,
    content TEXT NOT NULL,
    created_at TEXT NOT NULL,

    CHECK (rating BETWEEN 1 AND 5),
    CHECK (length(content) BETWEEN 1 AND 2000),

    FOREIGN KEY (user_id)
        REFERENCES users(id),

    FOREIGN KEY (product_id)
        REFERENCES products(id)
) STRICT;


CREATE TABLE orders (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    product_id INTEGER NOT NULL,
    quantity INTEGER NOT NULL,
    unit_price_vnd INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'placed',
    created_at TEXT NOT NULL,

    CHECK (quantity BETWEEN 1 AND 10),
    CHECK (unit_price_vnd > 0),

    CHECK (
        status IN (
            'placed',
            'processing',
            'shipped',
            'delivered',
            'cancelled'
        )
    ),

    FOREIGN KEY (user_id)
        REFERENCES users(id),

    FOREIGN KEY (product_id)
        REFERENCES products(id)
) STRICT;


CREATE TABLE shipments (
    id INTEGER PRIMARY KEY,
    order_id INTEGER NOT NULL UNIQUE,
    tracking_code TEXT NOT NULL UNIQUE,
    status TEXT NOT NULL,

    CHECK (
        status IN (
            'pending',
            'in_transit',
            'delivered'
        )
    ),

    FOREIGN KEY (order_id)
        REFERENCES orders(id)
) STRICT;


-- Indexes supporting common application queries.

CREATE INDEX idx_reviews_product_id
    ON reviews(product_id);

CREATE INDEX idx_reviews_user_id
    ON reviews(user_id);

CREATE INDEX idx_orders_user_id
    ON orders(user_id);

CREATE INDEX idx_orders_product_id
    ON orders(product_id);


PRAGMA user_version = 1;

COMMIT;
