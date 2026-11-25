#!/usr/bin/env bash
set -euo pipefail

# Restaura backup SQL(.gz) en la BD del Generador de Informes.
# Uso: ./scripts/restore_db.sh /ruta/backup.sql.gz

if [ $# -lt 1 ]; then
  echo "Uso: $0 /ruta/al/backup.sql.gz" >&2
  exit 1
fi

BACKUP="$1"
[ -f "$BACKUP" ] || { echo "No existe: $BACKUP" >&2; exit 1; }

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"
if [ -f .env ]; then set -a; source .env; set +a; fi
export DOCKER_HOST="${DOCKER_HOST:-unix:///run/podman/podman.sock}"

echo "[restore_db] Restaurando $BACKUP"
if [[ "$BACKUP" == *.gz ]]; then
  gunzip -c "$BACKUP" | podman compose exec -T db psql -U "${POSTGRES_USER:-informes_user}" -d "${POSTGRES_DB:-informes_produccion}"
else
  cat "$BACKUP" | podman compose exec -T db psql -U "${POSTGRES_USER:-informes_user}" -d "${POSTGRES_DB:-informes_produccion}"
fi
echo "[restore_db] OK"
