"""Shared Flask application foundation."""

import sqlite3
from pathlib import Path

from flask import Flask, current_app, g, jsonify, render_template
from jinja2 import ChoiceLoader, FileSystemLoader

from apps.common.config import build_config
from apps.common.database import connect_database

COMMON_DIR = Path(__file__).resolve().parent

REQUIRED_TABLES = {
    "users",
    "products",
    "reviews",
    "orders",
    "shipments",
}


def get_db():
    """Return one database connection per application context."""

    if "db" not in g:
        g.db = connect_database(current_app.config["DATABASE_PATH"])

    return g.db


def close_db(_error=None):
    """Close the database connection after context teardown."""

    db = g.pop("db", None)

    if db is not None:
        db.close()


def create_base_app(
    import_name: str,
    variant: str,
    config: dict | None = None,
) -> Flask:
    """Create an isolated Flask application instance."""

    app = Flask(
        import_name,
        static_folder=str(COMMON_DIR / "static"),
        static_url_path="/static",
    )

    app.config.from_mapping(build_config(variant))

    if config is not None:
        app.config.update(config)

    app.config["APP_VARIANT"] = variant
    app.config["DEBUG"] = False

    # Preserve HttpOnly as a shared security invariant.
    app.config["SESSION_COOKIE_HTTPONLY"] = True
    app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

    key = app.config.get("SECRET_KEY")

    if not isinstance(key, (str, bytes)) or len(key) < 32:
        raise RuntimeError("A strong application secret key is required.")

    # Prefer variant-specific templates when available.
    app.jinja_loader = ChoiceLoader(
        [
            FileSystemLoader(str(Path(app.root_path) / "templates")),
            FileSystemLoader(str(COMMON_DIR / "templates")),
        ]
    )

    # Release database connections automatically.
    app.teardown_appcontext(close_db)

    @app.get("/")
    def home():
        """Render the shared storefront landing page."""

        return render_template("foundation_home.html")

    @app.get("/health")
    def health():
        """Check basic application database readiness."""

        try:
            db = get_db()

            version = db.execute("PRAGMA user_version").fetchone()[0]

            rows = db.execute(
                "SELECT name FROM sqlite_master WHERE type = 'table'"
            ).fetchall()

            tables = {row["name"] for row in rows}

            if version != 1:
                return jsonify(status="unavailable"), 503

            if not REQUIRED_TABLES.issubset(tables):
                return jsonify(status="unavailable"), 503

        except (sqlite3.Error, OSError):
            return jsonify(status="unavailable"), 503

        return jsonify(status="ok"), 200

    return app
