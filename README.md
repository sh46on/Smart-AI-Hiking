# Smart Hiking App

A Django/ASGI application that assists trekking/hiking with AI-powered features (route planning, weather-aware suggestions, trail metadata). This README covers setup, development, and deployment (Daphne ASGI server).

## Features
- AI-assisted route recommendations
- Trail metadata and difficulty scoring
- Offline-capable map caching
- User accounts and saved hikes
- Real-time notifications via WebSockets

## Prerequisites
- Python 3.13 (use pyenv/venv)
- pip
- SQLite (for quick dev)
- (Optional) Docker & docker-compose

## Quickstart (local)
1. Clone repo
2. Create virtualenv and install:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```
3. Create `.env` (example keys below)
4. Apply migrations and create superuser:
```bash
python manage.py migrate
python manage.py createsuperuser
```
5. Start Redis (if using channels)
6. Run development server:
```bash
python manage.py runserver 0.0.0.0:8000
```

## Running with Daphne (ASGI)
Use Daphne for production or to serve channels:
```bash
# bind to all interfaces on port 8000
daphne -b 0.0.0.0 -p 8000 smart_hiking.asgi:application

or

daphne -p 8000 smart_hiking.asgi:application
```

## Environment variables (.env example)
```
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

## Database
- Recommended: Sqlite3 for dev, Postgres for production.
- Configure `DATABASES` in settings.py or via env vars.

## Static files
Collect static for production:
```bash
python manage.py collectstatic --noinput
```

## Tests & Quality
- Run tests:
```bash
python manage.py test
```
- Lint/format:
```bash
flake8
black .
```

## Docker (optional)
Provide a docker-compose.yml for production: Postgres, Redis, Daphne, and a static file service. Run:
```bash
docker-compose up --build
```

## Migrations & Releases
- Bump migrations on model changes:
```bash
python manage.py makemigrations
python manage.py migrate
```
- Backup DB and run migrations on deploy.

## Troubleshooting
- Ensure Redis is reachable if using channels.
- Check `DJANGO_SECRET_KEY` and `ALLOWED_HOSTS` in production.
- Inspect logs from Daphne and worker processes.

## Contributing
- Fork → branch → PR
- Follow code style and tests before merge.

## License
Specify project license in LICENSE file (e.g., MIT).

## Contact
Open issues or PRs in the repository for questions and feature requests.
