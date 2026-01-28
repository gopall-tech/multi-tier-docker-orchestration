#\!/bin/bash
# Database Backup Script
# Backs up PostgreSQL database to local file

set -e

# Configuration
BACKUP_DIR="./backups"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
CONTAINER_NAME="multi-tier-docker-orchestration-db-1"
DB_NAME="${POSTGRES_DB:-appdb}"
DB_USER="${POSTGRES_USER:-postgres}"
BACKUP_FILE="${BACKUP_DIR}/backup_${DB_NAME}_${TIMESTAMP}.sql"

echo "Starting backup of database..."

# Create backup directory
mkdir -p "${BACKUP_DIR}"

# Perform backup
docker exec "${CONTAINER_NAME}" pg_dump -U "${DB_USER}" "${DB_NAME}" > "${BACKUP_FILE}"

echo "Backup completed: ${BACKUP_FILE}"

# Compress backup
gzip "${BACKUP_FILE}"
echo "Backup compressed: ${BACKUP_FILE}.gz"
