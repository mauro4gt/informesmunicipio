#!/usr/bin/env bash
set -euo pipefail
# Backup PostgreSQL del Generador de Informes
# Uso: ./scripts/backup_db.sh [directorio_destino]

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"
if [ -f .env ]; then set -a; source .env; set +a; fi

DEST_DIR="${1:-$BASE_DIR/backups/db}"
TS="$(date +%Y%m%d_%H%M%S)"
mkdir -p "$DEST_DIR"
FILE="$DEST_DIR/${POSTGRES_DB:-informes_produccion}_${TS}.sql.gz"

export DOCKER_HOST="${DOCKER_HOST:-unix:///run/podman/podman.sock}"
echo "[backup_db] Generando backup en $FILE"
podman compose exec -T db pg_dump -U "${POSTGRES_USER:-informes_user}" -d "${POSTGRES_DB:-informes_produccion}" | gzip > "$FILE"
echo "[backup_db] OK: $FILE"
