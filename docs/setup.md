# Setup

## Development with docker

```bash
./commands/create_envs.sh                    # creates envs/dev/*/.env
docker compose up -d --build
docker compose exec backend python manage.py migrate
docker compose exec backend python manage.py createsuperuser
```

- App: http://localhost:8000, admin: http://localhost:8000/admin/
- Emails sent by Django (password reset...): http://localhost:5000
- Fake users: `docker compose exec backend python manage.py seed_users --count 10`
- Tests: `docker compose exec backend python manage.py test`

The `accounts` migration is committed, so a new project only runs `migrate`.
Run `makemigrations` after you change models and commit the new files.

## Development without docker

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements/dev.txt
cp envs/dev/django/.env.sample .env
```

Edit `.env`: `DB_HOST=localhost` (or use SQLite: `DB_ENGINE=django.db.backends.sqlite3`
and `DB_NAME=db.sqlite3`), `EMAIL_HOST=localhost`, `EMAIL_PORT=2525`.

```bash
cd core
python manage.py migrate
python manage.py runserver
```

## Production

You need a server with docker, a domain pointing to it and a reverse proxy
(nginx, traefik or caddy) that serves HTTPS and forwards to port 8000.

```bash
./commands/create_envs.sh prod
```

Edit both files, replacing every `change-me` and the example domains:

- `envs/prod/django/.env`: `SECRET_KEY` (a new random key), `ALLOWED_HOSTS`,
  `CSRF_TRUSTED_ORIGINS`, `DB_PASS`, email settings.
- `envs/prod/db/.env`: `POSTGRES_PASSWORD` (same value as `DB_PASS`).

```bash
docker compose -f docker-compose.prod.yml up -d --build
docker compose -f docker-compose.prod.yml exec backend python manage.py migrate
docker compose -f docker-compose.prod.yml exec backend python manage.py createsuperuser
```

Notes:
- Static files are served by WhiteNoise. Uploaded files (`media/`) are **not**
  served by Django when `DEBUG=False`: serve the `media` volume from your proxy
  or use object storage.
- Back up the `postgres_data` volume.
- Never reuse the development `SECRET_KEY` or passwords in production.

## Code quality and CI

```bash
pre-commit install            # black + flake8 before every commit
black . && flake8 .           # manual run, from the repository root
```

GitHub Actions (`.github/workflows/ci.yml`) runs lint, `check`,
`makemigrations --check`, `check --deploy`, the tests and builds both images.
