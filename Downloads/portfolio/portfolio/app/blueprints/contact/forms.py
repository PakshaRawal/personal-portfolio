"""
Contact form definition.

Using Flask-WTF gives us two important things for free:
1. CSRF protection (prevents other sites from submitting forms on your
   visitors' behalf).
2. Server-side validation, which is required — client-side (JS/HTML5)
   validation is just a UX nicety and can always be bypassed.
"""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField
from wtforms.validators import DataRequired, Email, Length, Optional


class ContactForm(FlaskForm):
    name = StringField(
        "Name", validators=[DataRequired(), Length(min=2, max=100)]
    )
    email = StringField(
        "Email", validators=[DataRequired(), Email(), Length(max=150)]
    )
    subject = StringField(
        "Subject", validators=[Optional(), Length(max=150)]
    )
    message = TextAreaField(
        "Message", validators=[DataRequired(), Length(min=10, max=5000)]
    )

    # Honeypot field: invisible to real users (hidden via CSS), but bots
    # that auto-fill every input will fill it in. No length/format
    # validator here on purpose — we want ANY value to pass form
    # validation so the route can silently "succeed" without storing or
    # emailing it (see routes.py). This is a lightweight anti-spam
    # measure that requires no external service (unlike reCAPTCHA).
    company_website = StringField("Company Website", validators=[Optional()])
