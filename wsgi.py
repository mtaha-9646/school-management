"""WSGI entrypoint for deployment on PythonAnywhere or other hosts."""
from __future__ import annotations

from app import create_app

application = create_app()
