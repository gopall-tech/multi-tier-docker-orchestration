#\!/bin/bash
# Database Restore Script
# Restores PostgreSQL database from backup file

set -e

if [ -z "$1" ]; then
    echo "Usage: ./restore-db.sh <backup_file.sql.gz>"
    exit 1
fi

BACKUP_FILE="$1"
DB_NAME="${POSTGRES_DB:-appdb}"
DB_USER="${POSTGRES_USER:-postgres}"

echo "Starting restore from: ${BACKUP_FILE}"

# Decompress if needed (uses docker compose exec so no hardcoded container name)
if [[ "$BACKUP_FILE" == *.gz ]]; then
    gunzip -c "${BACKUP_FILE}" | docker compose exec -T db psql -U "${DB_USER}" -d "${DB_NAME}"
else
    docker compose exec -T db psql -U "${DB_USER}" -d "${DB_NAME}" < "${BACKUP_FILE}"
fi

echo "Restore completed successfully\!"
