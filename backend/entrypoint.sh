#!/bin/sh
set -eu

python manage.py migrate --noinput
python manage.py collectstatic --noinput

if [ "${SEED_DEMO_DATA:-false}" = "true" ]; then
  : "${DEMO_PASSWORD:?Set DEMO_PASSWORD when SEED_DEMO_DATA=true}"
  python manage.py seed_pilot_demo --password "$DEMO_PASSWORD"
fi

exec gunicorn siwes_api.wsgi:application --bind "0.0.0.0:${PORT:-8000}" --workers "${GUNICORN_WORKERS:-3}" --access-logfile -
