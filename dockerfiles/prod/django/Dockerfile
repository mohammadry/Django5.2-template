FROM python:3.13-slim

LABEL maintainer="mohammadreza.yavar@gmail.com"

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /usr/src/app

COPY requirements/ /tmp/requirements/
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/requirements/prod.txt

COPY ./core .

# Run as an unprivileged user.
RUN useradd --system --no-create-home app \
    && mkdir -p /usr/src/app/media /usr/src/app/staticfiles \
    && chown -R app:app /usr/src/app
USER app

# Collect static files into the image (served by WhiteNoise). The values below
# are only used while building and are not stored in the image's environment.
RUN SECRET_KEY=build-only-key python manage.py collectstatic --noinput

EXPOSE 8000

# Tune the number of workers with the WEB_CONCURRENCY environment variable.
CMD ["gunicorn", "core.wsgi:application", "--bind", "0.0.0.0:8000", "--access-logfile", "-"]
