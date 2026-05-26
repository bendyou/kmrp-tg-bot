#!/bin/sh
set -e

echo "Running migrations..."
alembic upgrade head

echo "Loading seeds..."
python -m migrations.seeds.load_seeds

echo "Starting bot..."
exec python -m app.main
