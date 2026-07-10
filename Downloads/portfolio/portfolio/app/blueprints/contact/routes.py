"""
Contact blueprint: handles the contact form submission.

Flow:
1. Validate input server-side (never trust the client).
2. Reject silently if the honeypot field was filled in (likely a bot).
3. Persist the message to a local SQLite database (so you never lose a
   message even if email sending fails).
4. Attempt to send an email notification via SMTP, using credentials
   from environment variables (never hard-coded).
5. Rate-limit submissions per IP to reduce spam/abuse.
"""
import smtplib
import sqlite3
from email.message import EmailMessage

from flask import Blueprint, current_app, jsonify, request

from app import limiter
from app.blueprints.contact.forms import ContactForm

contact_bp = Blueprint("contact", __name__)


@contact_bp.route("/contact", methods=["POST"])
@limiter.limit("5 per minute")  # basic abuse protection
def submit_contact():
    form = ContactForm()

    if not form.validate_on_submit():
        return jsonify({"success": False, "errors": form.errors}), 400

    # Honeypot check: if this hidden field has anything in it, pretend
    # success (so the bot doesn't learn its submission was rejected) but
    # don't actually store or send anything.
    if form.company_website.data:
        return jsonify({"success": True}), 200

    name = form.name.data.strip()
    email = form.email.data.strip()
    subject = (form.subject.data or "New portfolio contact message").strip()
    message = form.message.data.strip()

    _save_message(name, email, subject, message)
    email_sent = _send_notification_email(name, email, subject, message)

    return jsonify(
        {
            "success": True,
            "email_sent": email_sent,
        }
    ), 200


def _save_message(name: str, email: str, subject: str, message: str) -> None:
    db_path = current_app.config["DATABASE_PATH"]
    with sqlite3.connect(db_path) as con:
        con.execute(
            "INSERT INTO contact_messages (name, email, subject, message) VALUES (?, ?, ?, ?)",
            (name, email, subject, message),
        )


def _send_notification_email(name: str, email: str, subject: str, message: str) -> bool:
    """Sends an email to the site owner. Returns True on success.

    If MAIL_SERVER isn't configured (e.g. in local dev), this just logs
    the message instead of failing the whole request.
    """
    mail_server = current_app.config.get("MAIL_SERVER")
    if not mail_server:
        current_app.logger.info(
            "MAIL_SERVER not configured — skipping email send. Message from %s <%s>: %s",
            name, email, message,
        )
        return False

    owner_email = current_app.config["OWNER_EMAIL"]
    mail_username = current_app.config["MAIL_USERNAME"]
    mail_password = current_app.config["MAIL_PASSWORD"]
    mail_port = current_app.config["MAIL_PORT"]
    use_tls = current_app.config["MAIL_USE_TLS"]

    msg = EmailMessage()
    msg["Subject"] = f"Portfolio contact: {subject}"
    msg["From"] = mail_username
    msg["To"] = owner_email
    msg["Reply-To"] = email
    msg.set_content(f"From: {name} <{email}>\n\n{message}")

    try:
        with smtplib.SMTP(mail_server, mail_port) as server:
            if use_tls:
                server.starttls()
            if mail_username and mail_password:
                server.login(mail_username, mail_password)
            server.send_message(msg)
        return True
    except Exception as exc:  # noqa: BLE001 - we want to log & continue, not crash the request
        current_app.logger.error("Failed to send contact email: %s", exc)
        return False
