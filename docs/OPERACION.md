# Operación y mantenimiento

## Servicios

- `db`: PostgreSQL 16, volumen `postgres_data`.
- `backend`: FastAPI + DOCX/PDF + Alembic.
- `web`: Nginx sirviendo frontend y proxy `/api` al backend.

## Comandos útiles

```bash
cd /opt/generador-produccion
export DOCKER_HOST=unix:///run/podman/podman.sock

podman compose ps
podman compose logs -f --tail=100 backend
podman compose logs -f --tail=100 web
podman compose exec -T db psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "select id,numero,estado from informes order by id desc limit 10;"
```

## Backup programado (cron)

Ejemplo diario 01:30:

```cron
30 1 * * * cd /opt/generador-produccion && DOCKER_HOST=unix:///run/podman/podman.sock ./scripts/backup_db.sh /opt/backups/generador/db >> /var/log/generador-backup.log 2>&1
35 1 * * * cd /opt/generador-produccion && ./scripts/backup_docs.sh /opt/backups/generador/docs >> /var/log/generador-backup.log 2>&1
```

## Restauración

1. Detener escrituras (ventana de mantenimiento).
2. Restaurar BD: `./scripts/restore_db.sh <backup.sql.gz>`.
3. Restaurar documentos si aplica: `./scripts/restore_docs.sh <backup.tar.gz>`.
4. Reiniciar backend/web: `podman compose restart backend web`.

## Sesiones

Cada pestaña del navegador conserva su propia sesión (`sessionStorage`). Varios usuarios —incluido el administrador— pueden estar ingresados simultáneamente desde distintas pestañas o equipos. Un token nuevo no invalida los anteriores y un "Salir" solo cierra la pestaña actual.

## Incidentes comunes

- **502 Bad Gateway**: backend reiniciado/recreado; ejecutar `podman compose restart web`.
- **PDF falla**: revisar logs backend; confirmar `soffice` en contenedor; DOCX debe seguir descargable.
- **Error numeración/permisos**: revisar conexión DB, migraciones y logs.
