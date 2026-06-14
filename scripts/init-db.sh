#!/bin/bash

set -e

echo "Initializing database..."

# Wait for PostgreSQL to be ready
echo "Waiting for PostgreSQL..."
until docker-compose exec -T postgres pg_isready -U $DB_USER; do
  sleep 1
done

echo "PostgreSQL is ready"

# Run Alembic migrations
echo "Running database migrations..."
docker-compose exec -T backend alembic upgrade head

echo "Database initialization complete"
