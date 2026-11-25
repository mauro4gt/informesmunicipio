#!/usr/bin/env bash
set -euo pipefail
# Restaura backup de documentos/plantillas
# Uso: ./scripts/restore_docs.sh /ruta/docs_templates_*.tar.gz

if [ $# -lt 1 ]; then echo "Uso: $0 /ruta/backup.tar.gz" >&2; exit 1; fi
BACKUP="$1"
[ -f "$BACKUP" ] || { echo "No existe: $BACKUP" >&2; exit 1; }

BASE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$BASE_DIR"
tar -xzf "$BACKUP"
echo "[restore_docs] OK: restaurado desde $BACKUP"
