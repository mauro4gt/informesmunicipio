#!/usr/bin/env bash
set -euo pipefail
# Backup de documentos generados y plantillas
# Uso: ./scripts/backup_docs.sh [directorio_destino]

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"
DEST_DIR="${1:-$BASE_DIR/backups/docs}"
TS="$(date +%Y%m%d_%H%M%S)"
mkdir -p "$DEST_DIR"
FILE="$DEST_DIR/docs_templates_${TS}.tar.gz"

tar -czf "$FILE" documents templates .env.example
echo "[backup_docs] OK: $FILE"
