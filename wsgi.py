"""
WSGI entry point for Gunicorn (used by Render).
Run:  gunicorn wsgi:app
"""

from app import app as application

# Gunicorn looks for `app` by default; expose both names
app = application
