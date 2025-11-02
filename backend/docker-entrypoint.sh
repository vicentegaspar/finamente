#!/bin/bash
set -e

# Wait for PostgreSQL to be ready
# Using default values that match docker-compose.yml
echo "Waiting for PostgreSQL to be ready..."
until pg_isready -h postgres -U ${POSTGRES_USER:-finamente_user} -d ${POSTGRES_DB:-finamente} > /dev/null 2>&1; do
  echo "PostgreSQL is unavailable - sleeping"
  sleep 1
done

echo "PostgreSQL is ready!"

# Run database migrations
echo "Running database migrations..."
alembic upgrade head

# Execute the command passed to the container
echo "Starting application..."
exec "$@"

