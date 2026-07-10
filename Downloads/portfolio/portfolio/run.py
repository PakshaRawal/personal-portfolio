"""
Local development entry point.

Run with:  python run.py
In production, use a WSGI server instead (see README.md) — Flask's
built-in server (which this uses) is not meant for production traffic.
"""
from app import create_app

app = create_app()

if __name__ == "__main__":
    app.run(debug=app.config["DEBUG"], port=5000)
