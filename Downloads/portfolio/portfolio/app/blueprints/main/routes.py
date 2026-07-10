"""
Main blueprint: renders the portfolio pages themselves.
All content comes from the JSON files in app/data/, so you can update
your projects, skills, experience, etc. without touching any Python code.
"""
from flask import Blueprint, render_template, send_from_directory, current_app

from app import load_json_data
from app.blueprints.contact.forms import ContactForm

main_bp = Blueprint("main", __name__)


@main_bp.route("/")
def index():
    profile = load_json_data("profile.json")
    projects = load_json_data("projects.json")
    skills = load_json_data("skills.json")
    experience = load_json_data("experience.json")
    education = load_json_data("education.json")
    testimonials = load_json_data("testimonials.json")
    form = ContactForm()

    return render_template(
        "index.html",
        profile=profile,
        projects=projects,
        skills=skills,
        experience=experience,
        education=education,
        testimonials=testimonials,
        form=form,
    )


@main_bp.route("/resume")
def resume():
    """Serves the CV/resume file for download.

    Put your actual file at app/static/files/cv.pdf (the filename is
    configurable in app/data/profile.json -> "resume_file").
    """
    profile = load_json_data("profile.json")
    directory = current_app.static_folder + "/files"
    return send_from_directory(directory, profile["resume_file"], as_attachment=True)
