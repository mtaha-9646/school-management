# Responsive Observation & Coaching Platform

A Flask-powered platform that helps schools orchestrate observation workflows, coaching cycles, and leadership analytics. The project ships with a modern Tailwind + Flowbite front end and deployment scaffolding that works on [PythonAnywhere](https://www.pythonanywhere.com/) or any WSGI host.

## Features

- Modular Flask application factory with blueprints for web views, authentication, and JSON APIs.
- SQLAlchemy data model covering schools, users, observations, coaching cycles, and notifications.
- TailwindCSS + Flowbite responsive interface with a marketing landing page and role-aware dashboard.
- Flask-WTF forms for secure authentication flows and CSRF protection.
- CLI utilities for seeding demo data and creating administrator accounts.
- Ready-to-use `wsgi.py` entry point for managed hosting providers.

## Getting Started

```bash
python -m venv .venv
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate
pip install -r requirements.txt
flask --app manage.py db upgrade  # initialize the database
flask --app manage.py seed-data   # optional demo records
flask --app manage.py run --debug
```

The application will be available at http://127.0.0.1:5000.

## Environment Variables

| Variable | Description | Default |
| --- | --- | --- |
| `SECRET_KEY` | Session secret | `dev-secret-key` |
| `DATABASE_URL` | SQLAlchemy database URI | `sqlite:///observation_platform.db` |
| `SITE_NAME` | Branding text used in the footer | `Responsive Observation & Coaching` |
| `UPLOAD_FOLDER` | Directory for uploaded artifacts | `uploads` |

Configure these in PythonAnywhere or your hosting environment before deployment.

## Deployment

1. Upload the project files to PythonAnywhere.
2. Create a virtualenv and install the dependencies listed in `requirements.txt`.
3. Set environment variables via the PythonAnywhere dashboard.
4. Run `flask --app manage.py db upgrade` to create tables.
5. Point the WSGI configuration to `wsgi.py` and reload the web app.

## Testing

The project ships with a lightweight `TestingConfig` that switches the database to an in-memory SQLite instance. Tests can import `create_app` and supply this configuration class to spin up an isolated application context.
