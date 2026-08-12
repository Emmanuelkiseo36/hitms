#!/usr/bin/env bash
# HITMS PostgreSQL backup script
set -euo pipefail

BACKUP_DIR="${BACKUP_DIR:-./backups}"
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
FILE="$BACKUP_DIR/hitms_backup_$TIMESTAMP.sql"

mkdir -p "$BACKUP_DIR"
pg_dump -U "${POSTGRES_USER:-hitms}" -h "${POSTGRES_HOST:-localhost}" "${POSTGRES_DB:-hitms}" > "$FILE"
echo "Backup saved to $FILE"
