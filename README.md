# Generador de Informes de Paso a Producción

Aplicación web interna para generar **Informes de Paso a Producción** en formato DOCX y PDF, con número editable `PRD-PP-AAAA-NNNN`, historial, catálogos, control de usuarios y respaldo operativo.

## Stack

- **Backend:** FastAPI, SQLAlchemy 2.x, Alembic, PostgreSQL 16, python-docx, LibreOffice headless.
- **Frontend:** React, Vite, Bootstrap 5, Nginx.
- **Infraestructura:** Podman + podman-docker + Docker Compose plugin, SELinux Enforcing (`:Z`), firewalld, Rocky/AlmaLinux 10.

## Estructura

```text
/opt/generador-produccion/
├── backend/                 # API FastAPI, modelos, migraciones, servicios DOCX/PDF
├── frontend/                # SPA React + Vite + Bootstrap
├── database/init/           # Inicialización DB (si aplica)
├── documents/               # Informes generados y adjuntos (volumen persistente)
├── templates/               # Logo/plantillas
├── scripts/                 # Backup/restore
├── docs/                    # Documentación adicional
├── docker-compose.yml
├── .env.example
└── README.md
```

## Requisitos del servidor

- Rocky Linux / AlmaLinux 10.
- SELinux en `Enforcing`.
- firewalld activo con puertos 80/443 según corresponda.
- Podman, podman-docker, docker compose plugin.
- Zona horaria `America/Guayaquil`.

> No instalar Python/Node/PostgreSQL/LibreOffice/fonts en el host para la operación normal; todo corre en contenedores.

## Configuración

1. Copiar variables de entorno:
   ```bash
   cd /opt/generador-produccion
   cp .env.example .env
   ```
2. Ajustar `.env` (dominio/IP, credenciales DB, `SECRET_KEY`, admin inicial, numeración).
3. Variables clave:
   - `ADMIN_USERNAME`, `ADMIN_PASSWORD`, `ADMIN_FULL_NAME`: administrador inicial (se crea al iniciar si no existe).
   - `INITIAL_REPORT_YEAR`, `INITIAL_REPORT_LAST_NUMBER`: base del contador interno. El número de cada informe se digita manualmente en el formulario.
   - `DATABASE_URL`: conexión interna al servicio `db`.

## Despliegue

```bash
cd /opt/generador-produccion
export DOCKER_HOST=unix:///run/podman/podman.sock

# Habilitar inicio de contenedores al arrancar
systemctl enable --now podman.socket
systemctl enable --now podman-restart.service

# Construir y levantar
podman compose up -d --build

# Estado
podman compose ps
```

Aplicación: `http://APP_DOMAIN/` (por defecto `http://172.25.4.155/`).

## Actualización

```bash
cd /opt/generador-produccion
export DOCKER_HOST=unix:///run/podman/podman.sock
./scripts/backup_db.sh
./scripts/backup_docs.sh
podman compose up -d --build
podman compose ps
```

## Migraciones y arranque

- El backend ejecuta `alembic upgrade head` al iniciar (según configuración de arranque del contenedor).
- El usuario administrador inicial se crea/asegura desde `.env`.
- Catálogos base se precargan si están vacíos.

## Sesiones

- El backend emite un token independiente por inicio de sesión (`jti` único), sin invalidar los anteriores.
- El frontend guarda la sesión en `sessionStorage`, por lo que cada pestaña tiene su propio usuario y token.
- Administradores y técnicos pueden tener varias sesiones abiertas al mismo tiempo; salir de una pestaña no afecta a las demás.
- No hay límite de sesiones simultáneas; se verifica con 10 sesiones abiertas a la vez (`python -m tests.test_multiple_sessions` dentro del backend).
- Al cerrar una pestaña termina solo esa sesión. Si se expira el token, esa pestaña vuelve al inicio de sesión.

## Numeración

- Formato: `PRD-PP-AAAA-NNNN` (ej. `PRD-PP-2026-0286`).
- El prefijo `PRD-PP-` queda fijo en el formulario; el usuario ingresa el **año** (4 dígitos) y la **numeración** (hasta 4 dígitos, rellenada con ceros a la izquierda).
- Ejemplo: año `2026` + numeración `286` → `PRD-PP-2026-0286`. El backend valida el formato y que no esté repetido entre informes activos.
- Los dos parámetros son editables también al editar un informe.
- Al anular un informe, si era el último número del año, ese número queda disponible. El registro anulado conserva su número en el historial.

## Evidencias con imágenes

- En **1. Antecedente** y en **3. Base de Datos** hay un campo de descripción/resumen donde se pueden pegar imágenes con **Ctrl+V**.
- Las imágenes se guardan en la tabla `adjuntos` (`antecedente` / `evidencia_bd`) y se incluyen en el DOCX/PDF.
- En ambos bloques se pueden **quitar** las imágenes pendientes antes de guardar y **eliminar** las ya guardadas.

## Backups

### Base de datos
```bash
cd /opt/generador-produccion
export DOCKER_HOST=unix:///run/podman/podman.sock
./scripts/backup_db.sh                 # crea backups/db/*.sql.gz
./scripts/restore_db.sh backups/db/archivo.sql.gz
```

### Documentos y plantillas
```bash
./scripts/backup_docs.sh               # crea backups/docs/*.tar.gz
./scripts/restore_docs.sh backups/docs/archivo.tar.gz
```

Recomendación: programar backup diario por cron y copiar a almacenamiento externo.

## Pruebas

```bash
cd /opt/generador-produccion
export DOCKER_HOST=unix:///run/podman/podman.sock
# Pruebas dentro del backend (no requieren pytest)
podman compose exec -T backend python -m tests.test_concurrency_numbering
podman compose exec -T backend python -m tests.test_multiple_sessions
podman compose exec -T backend python -m tests.test_numero_manual
```

## Notas operativas

- **SELinux:** volúmenes montados con `:Z`.
- **Firewall:** abrir 80/443 según exposición.
- **PDF:** requiere LibreOffice en contenedor backend; si falla la conversión, el DOCX queda disponible y la API devuelve error descriptivo.
- **Adjuntos:** se guardan en `documents/adjuntos/<informe_id>/`.
- **Seguridad:** cambiar `SECRET_KEY`, credenciales DB y contraseña admin antes de producción real.

## Troubleshooting

- Ver logs: `podman compose logs -f backend web db`
- Salud: `curl -fsS http://127.0.0.1/health`
- Si web devuelve 502 tras recrear backend: `podman compose restart web`.
- Verificar socket compose: `systemctl status podman.socket`.
