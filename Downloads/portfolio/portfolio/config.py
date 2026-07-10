"""
Central configuration, loaded from environment variables.

Keeping all config in one place (and never hard-coding secrets in code)
is a basic but important security practice: it lets you use different
settings per environment (dev/staging/prod) and keeps secrets out of
version control.
"""
import os
from dotenv import load_dotenv

load_dotenv()  # reads a local .env file if present


def _bool_env(name: str, default: str = "False") -> bool:
    return os.environ.get(name, default).strip().lower() in {"1", "true", "yes", "on"}


class Config:
    # --- Core Flask settings ---
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-key-not-secure-change-me")
    FLASK_ENV = os.environ.get("FLASK_ENV", "production")
    DEBUG = FLASK_ENV == "development"

    # --- Site owner info ---
    OWNER_NAME = os.environ.get("OWNER_NAME", "Your Name")
    OWNER_EMAIL = os.environ.get("OWNER_EMAIL", "you@example.com")

    # --- Mail (contact form notifications) ---
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USE_TLS = _bool_env("MAIL_USE_TLS", "True")
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")

    # --- Rate limiting (protects the contact form from spam/abuse) ---
    RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")

    # --- Database (simple SQLite file storing contact messages) ---
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    DATABASE_PATH = os.path.join(BASE_DIR, "instance", "contact_messages.sqlite3")

    # --- Content Security Policy / security headers toggle ---
    FORCE_HTTPS = _bool_env("FORCE_HTTPS", "False")
