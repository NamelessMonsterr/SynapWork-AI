#!/usr/bin/env bash
# prestart.sh — Runs before the backend starts in Docker.
# 1. Waits for the DB to be ready (via backend_pre_start.py)
# 2. Runs Alembic migrations to bring schema up to date
# 3. Seeds initial data (first superuser, etc.)

set -e

echo '{"phase":"database_validation","status":"waiting"}'
python -m app.backend_pre_start --phase database

echo '{"phase":"migration_validation","status":"running"}'
alembic upgrade head

echo '{"phase":"seed_validation","status":"running"}'
python -m app.initial_data

echo '{"phase":"bootstrap_validation","status":"running"}'
python -m app.backend_pre_start --phase full

echo '{"phase":"bootstrap_validation","status":"passed"}'
