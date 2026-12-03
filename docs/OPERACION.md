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

## Separación de documentos históricos por informe

Antes de actualizar a la migración `0005_documentos_por_informe`, detener las
escrituras y respaldar juntos PostgreSQL y el volumen de documentos. Aplicar
`alembic upgrade head` con el volumen real montado y el backend anterior detenido.
El contenedor ejecuta este comando al arrancar. La migración copia los archivos
cuya pertenencia puede determinar y conserva los originales. Las rutas nuevas
son `documents/informes/<id>/informe.docx` y `informe.pdf` en el mismo directorio.

Revisar en los logs de migración los mensajes **Revisión de respaldo pendiente**.
Identifican el ID, formato y motivo. Las rutas pendientes se conservan como
referencia y la API devuelve HTTP 409 para el documento afectado. Si el PDF ya
existe en su ruta verificada, se puede descargar aunque el DOCX siga pendiente.

Para recuperar un caso, cotejar el ID y el contenido del informe con un respaldo
tomado antes de la colisión. Guardar el archivo verificado en la carpeta de ese
ID, con el nombre interno correspondiente y permisos del backend. En una
transacción, actualizar la columna `docx_path` o `pdf_path` de ese ID a la ruta
absoluta nueva. Antes de actualizar, confirmar que la columna conserva la ruta
pendiente revisada. Verificar la descarga y registrar el origen del archivo.
Si el original no se encuentra, escalar a gestión documental para decidir si
procede reconstruirlo como una nueva copia. Un archivo plano sin referencia
en la base requiere atribución manual antes de recuperarlo.

Mantener una copia del volumen y la base anteriores a la migración. Volver a
ejecutar una versión anterior que genere archivos por número reintroduce el
riesgo de colisión. En caso de reversa, mantener las escrituras suspendidas
hasta confirmar una versión que conserve las rutas por ID.

Para verificar la reutilización con todos los servicios instalados, ejecutar
`python -m tests.test_document_isolation` dentro del backend de una instancia
descartable. La prueba deja informes de ejemplo con el año 2098. La prueba
de migración puede ejecutarse con `python -m unittest tests.test_document_migration`
y usa SQLite y archivos temporales.

## Despliegue en una plataforma de un solo contenedor

Para un servicio Docker que compila desde GitHub, dejar **Root Directory** vacío
(raíz del repositorio) y usar **Dockerfile Path** `./Dockerfile`. Este Dockerfile
compila React y sirve la aplicación y `/api` desde el mismo origen. Sigue el
`PORT` que proporciona la plataforma y expone `/health` para la comprobación
de salud. Docker Compose sigue siendo una opción para alojar también la base.

Configurar en el servicio `DATABASE_URL` con una conexión PostgreSQL persistente,
`SECRET_KEY` y `ADMIN_PASSWORD` con valores propios. Configurar `APP_URL` con
la URL HTTPS del servicio. Si se usa una base externa, utilizar el modo TLS
recomendado por el proveedor. El contenedor ejecuta Alembic al iniciar.

Para conservar DOCX, PDF y evidencias entre reinicios y despliegues, montar
almacenamiento persistente en `/app/documents`, o indicar la ruta montada con
`DOCUMENTS_DIR`. El volumen debe permitir escritura al UID 1000. Los planes
gratuitos con sistema de archivos efímero pueden servir para una prueba, pero
pierden esos archivos al reemplazar el contenedor. Para trasladar datos
existentes, restaurar la base y el volumen juntos antes de arrancar.

Compilación local equivalente desde el directorio raíz:

```sh
docker build -t informesmunicipio-web -f Dockerfile .
```
