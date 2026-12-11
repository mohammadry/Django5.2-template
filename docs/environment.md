# Environment variables

All settings that change between machines or environments are read from
environment variables (`python-decouple`, see `core/core/settings.py`).

## The `envs/` folder

One folder per environment, one sub-folder per service. Only the
`.env.sample` files are committed; the real `.env` files are created from
them and are ignored by git.

```
envs/
  dev/
    django/.env.sample     Django container (docker-compose.yml)
    db/.env.sample         PostgreSQL container
  prod/
    django/.env.sample     Django container (docker-compose.prod.yml)
    db/.env.sample         PostgreSQL container
```

Create the real files (existing `.env` files are never overwritten):

```bash
./commands/create_envs.sh          # dev
./commands/create_envs.sh prod     # production
./commands/create_envs.sh all
```

Windows without bash (PowerShell), for dev:

```powershell
Copy-Item envs\dev\django\.env.sample envs\dev\django\.env
Copy-Item envs\dev\db\.env.sample envs\dev\db\.env
```

Adding a service (e.g. `redis`, `nginx`)? Create `envs/<env>/<service>/.env.sample`
and reference `./envs/<env>/<service>/.env` in the compose file's `env_file`.

Running Django **without** docker: copy `envs/dev/django/.env.sample` to `.env`
in the repository root (python-decouple finds it there) and adjust `DB_HOST`
and `EMAIL_HOST` (see below).

## Django variables

| Variable | Default | Description |
| --- | --- | --- |
| `SECRET_KEY` | none (required) | Signs sessions, cookies and reset links. Use a different random key per project. Never commit it. |
| `DEBUG` | `False` | `True` only in development. Also switches the email and security settings. |
| `ALLOWED_HOSTS` | `localhost,127.0.0.1,[::1]` | Comma-separated host names. |
| `CSRF_TRUSTED_ORIGINS` | empty | Comma-separated origins with scheme, e.g. `https://example.com` (production). |
| `TIME_ZONE` | `UTC` | Django time zone. |
| `LOG_LEVEL` | `INFO` | Root log level (console). |
| `SHOW_DEBUGGER_TOOLBAR` | `False` | Django debug toolbar (dev only, needs `requirements/dev.txt`). |
| `COMINGSOON` | `False` | Replaces every page with `comingsoon.html`. |

## Production security (only when `DEBUG=False`)

| Variable | Default | Description |
| --- | --- | --- |
| `HTTPS_ONLY` | `True` | Redirects to HTTPS and sets secure cookies. |
| `BEHIND_PROXY` | `False` | Set `True` when a reverse proxy terminates TLS and sends `X-Forwarded-Proto`, otherwise `HTTPS_ONLY` can cause redirect loops. |
| `SECURE_HSTS_SECONDS` | `3600` | Start small, raise to `31536000` once HTTPS works. |

## Database

| Variable | Default | Description |
| --- | --- | --- |
| `DB_ENGINE` | `django.db.backends.postgresql` | Use `django.db.backends.sqlite3` for SQLite. |
| `DB_NAME` | `postgres` | Database name (file path for SQLite). |
| `DB_USER` | `postgres` | |
| `DB_PASS` | `postgres` | |
| `DB_HOST` | `db` | `db` inside docker compose, `localhost` when Django runs on your machine. |
| `DB_PORT` | `5432` | |

The PostgreSQL container reads `POSTGRES_DB`, `POSTGRES_USER` and
`POSTGRES_PASSWORD` from `envs/<env>/db/.env`. They must match
`DB_NAME`, `DB_USER` and `DB_PASS`.

## Email

With `DEBUG=True` emails are sent to smtp4dev and these are the only variables
used:

| Variable | Default | Description |
| --- | --- | --- |
| `EMAIL_HOST` | `smtp4dev` | `localhost` when Django runs outside docker. |
| `EMAIL_PORT` | `25` | `2525` when Django runs outside docker. |

With `DEBUG=False` a real SMTP server is used:

| Variable | Default |
| --- | --- |
| `EMAIL_BACKEND` | `django.core.mail.backends.smtp.EmailBackend` |
| `EMAIL_HOST` | `smtp.example.com` |
| `EMAIL_PORT` | `465` |
| `EMAIL_HOST_USER` | `noreply@example.com` |
| `EMAIL_HOST_PASSWORD` | `password` |
| `EMAIL_USE_SSL` | `True` |
| `EMAIL_USE_TLS` | `False` |

`DEFAULT_FROM_EMAIL` (default `noreply@example.com`) applies to both.
