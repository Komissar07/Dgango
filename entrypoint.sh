#!/bin/sh
set -e

# entrypoint.sh — ждёт базу, запускает миграции, собирает статику и загружает фикстуры, затем стартует Gunicorn

# Параметры подключения к Postgres берутся из env vars
DB_HOST=${POSTGRES_HOST}
DB_PORT=${POSTGRES_PORT}
DB_USER=${POSTGRES_USER}

echo "Waiting for database at $DB_HOST:$DB_PORT..."
# Ждём пока Postgres станет доступен
until pg_isready -h "$DB_HOST" -p "$DB_PORT" -U "$DB_USER"; do
  echo "Postgres is unavailable - sleeping"
  sleep 2
done

echo "Database is up — running migrations"
python manage.py migrate --noinput

echo "Collect static files"
python manage.py collectstatic --noinput

echo "Ensure product images are available in MEDIA_ROOT"
# Копируем статические изображения продуктов в media/products, если они там отсутствуют
if [ -d "/code/static/img/products" ]; then
  mkdir -p /code/media/products
  # Копируем только те файлы, которых ещё нет в media
  for f in /code/static/img/products/*; do
    [ -e "$f" ] || continue
    base=$(basename "$f")
    if [ ! -e "/code/media/products/$base" ]; then
      cp "$f" "/code/media/products/$base" || true
    fi
  done
fi

echo "Entrypoint: loading fixtures..."
python load_fixtures.py || echo "load_fixtures.py returned non-zero (see output above)"

echo "Starting Gunicorn"
exec gunicorn config.wsgi:application --bind 0.0.0.0:8000
