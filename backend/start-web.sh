#!/bin/sh
set -eu

: "${DATABASE_URL:?Configura DATABASE_URL con la conexión a PostgreSQL.}"
: "${SECRET_KEY:?Configura SECRET_KEY para firmar las sesiones.}"
: "${ADMIN_PASSWORD:?Configura ADMIN_PASSWORD para crear el administrador.}"

case "$SECRET_KEY" in
    change-me|cambiar_este_secreto_jwt_largo_y_aleatorio)
        echo "Configura SECRET_KEY con un valor propio." >&2
        exit 1
        ;;
esac
case "$ADMIN_PASSWORD" in
    admin|cambiar_clave_admin)
        echo "Configura ADMIN_PASSWORD con un valor propio." >&2
        exit 1
        ;;
esac

alembic upgrade head
exec uvicorn app.main:app --host 0.0.0.0 --port "${PORT:-10000}"
