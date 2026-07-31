"""
wsgi.py
Production entry point for Gunicorn.
"""
from app import create_app

app = create_app()

# Note: Do NOT add app.run() here. Gunicorn will serve the `app` object.
