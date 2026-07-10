"""
Application factory.

Using the "app factory" pattern (instead of one global Flask app object)
keeps the code modular and testable, and is the standard recommended
approach for any Flask project that will grow beyond a single file.
"""
import json
import os
import sqlite3

from flask import Flask
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

from config import Config

limiter = Limiter(key_func=get_remote_address)


def create_app(config_class: type = Config) -> Flask:
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_object(config_class)

    os.makedirs(app.instance_path, exist_ok=True)

    _init_db(app)
    limiter.init_app(app)

    # --- Blueprints (modular routes) ---
    from app.blueprints.main.routes import main_bp
    from app.blueprints.contact.routes import contact_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(contact_bp)

    _register_security_headers(app)
    _register_context_processors(app)
    _register_error_handlers(app)

    return app


def _init_db(app: Flask) -> None:
    """Create the contact_messages table if it doesn't exist yet."""
    db_path = app.config["DATABASE_PATH"]
    os.makedirs(os.path.dirname(db_path), exist_ok=True)
    with sqlite3.connect(db_path) as con:
        con.execute(
            """
            CREATE TABLE IF NOT EXISTS contact_messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                subject TEXT,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )


def _register_security_headers(app: Flask) -> None:
    """Add a handful of standard, low-risk security headers to every response."""

    @app.after_request
    def set_secure_headers(response):
        response.headers["X-Content-Type-Options"] = "nosniff"
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"
        if app.config.get("FORCE_HTTPS"):
            response.headers["Strict-Transport-Security"] = "max-age=63072000; includeSubDomains"
        return response


def _register_context_processors(app: Flask) -> None:
    """Make owner info available in every template automatically."""

    @app.context_processor
    def inject_owner_info():
        return {
            "owner_name": app.config["OWNER_NAME"],
            "owner_email": app.config["OWNER_EMAIL"],
            "profile":load_json_data("profile.json"),
        }


def _register_error_handlers(app: Flask) -> None:
    from flask import render_template

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    @app.errorhandler(500)
    def server_error(e):
        return render_template("500.html"), 500


def load_json_data(filename: str):
    """Helper to load a JSON content file from app/data/."""
    base_dir = os.path.abspath(os.path.dirname(__file__))
    path = os.path.join(base_dir, "data", filename)
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)
