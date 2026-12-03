# Plan de modernización, entrega y operación

## Matriz tecnológica y compatibilidad

| Actual | Objetivo propuesto | Esfuerzo y prioridad | Criterio de compatibilidad |
|---|---|---|---|
| Python 3.12 / Debian Bookworm | Mantener 3.12 parcheado en etapa 1. Evaluar Python 3.14 y Debian soportado en etapa 2 | Medio / alta | Wheels de psycopg/Pillow, fuentes y LibreOffice disponibles. Sin cambios en hashes, layout ni fechas. |
| FastAPI 0.115.6 / Starlette 0.41.3 / multipart 0.0.12 | Línea FastAPI mantenida que admita Starlette y multipart corregidos, resolver conjuntamente y volver a escanear | Medio / inmediata | OpenAPI, formularios, tamaños, descargas y compatibilidad Pydantic. Migrar hooks a lifespan después de estabilizar. |
| python-jose / Passlib | Actualizar JOSE en primera etapa. Evaluar PyJWT con backend activo y argon2-cffi, conservando validación de hashes existentes | Medio / alta | Validar semántica de JWT, expiración, rotación, usuarios inactivos y 10 sesiones. Evitar forzar recambio de hashes fuera de flujo aprobado. |
| Pillow 11 / LibreOffice 7.4 / python-docx 1.1.2 | Pillow parcheado según catálogo y versión Python. LibreOffice en rama con mantenimiento del proveedor. Fijar binarios, fuentes y versiones junto al render | Medio / alta | Pruebas doradas DOCX/PDF, fotos válidas, firmas, encabezados, paginado y fechas. |
| Node 20 / React 18 / Router 6 / Vite 5 | Node 24 LTS. Router 7.18.7 y Vite 8.4.1 como candidatos sugeridos por npm en esta resolución, o parches posteriores verificados. React 19 en PR separado | Medio / alta para toolchain, media para React | Lockfile, plugin Vite compatible, build, login por pestaña, rutas profundas, catálogos, filtros, adjuntos y downloads. Verificar motores admitidos. |
| PostgreSQL 16 / SQLAlchemy 2 / Alembic 1.14 | Mantener 16 con parches mientras tenga soporte. Evaluar una versión mayor según estándar institucional y ensayos | Medio / media | Revisar extensiones, restauración, constraints, bloqueos, réplicas y plan sin degradar numeración. |
| Nginx 1.27 / Compose monohost | Rama estable actual del proveedor, imágenes por digest, TLS en borde aprobado. OpenShift condicional | Medio a alto / alta para borde, media para plataforma | Imagen con UID arbitrario para OpenShift, PVC/objetos, NetworkPolicy, rutas HTTPS y probes. |

Las líneas objetivo se deben verificar con fuentes de soporte y bases de avisos al aprobar cada PR. El salto a React 19 es viable sin reescritura y requiere regresión de rutas, eventos y archivos. .NET, Java, Jakarta EE, Spring, AngularJS y WildFly no forman parte de este repositorio. SIRECQ, ArcGIS, IIS, Oracle, SQL Server, SOAP y LDAP/AD se tratarían como proyectos o requisitos de integración separados. Si se aprueba autenticación corporativa, evaluar OIDC sobre el IdP que administra AD, mapear grupos corporativos y ensayar caída del proveedor y acceso de contingencia.

## Ruta de remediación

| Horizonte / prioridad | Hallazgo | Impacto | Riesgo | Esfuerzo | Acción |
|---|---|---|---|---|---|
| Quick win / P0 | Valores sensibles de reserva y HTTP | Sesión y confidencialidad | Crítico condicionado | 1–3 días | Bloquear valores de ejemplo en producción, revisar terminación TLS y rotar si ya se usaron. |
| Quick win / P0 | Misma ruta tras reutilizar número | Integridad de archivo histórico | Alto | 3–5 días | Usar ID y revisión inmutables, preservar formato visible y reconciliar archivos existentes. |
| Corto / P1 | Avisos de dependencias y ausencia de locks | Exposición y builds variables | Alto | 3–7 días | Actualizar en grupos, generar locks y SBOM, ejecutar escaneo y pruebas. |
| Corto / P1 | Permisos amplios y cargas basadas en extensión | Acceso y disponibilidad | Alto | 4–8 días | Aprobar matriz, aplicar autorización y límites de entrada y validar roles. |
| Corto / P1 | Restore puede quedar parcial | Continuidad | Alto | 2–5 días | Sets coordinados, parada ante error, destino alterno y simulacro con RTO/RPO medidos. |
| Mediano / P2 | Deuda en render y API | Incidencias, latencia | Medio | 1–3 semanas | Paginación, límites y telemetría. Separar render y estabilizar archivos antes de escalar. |
| Largo / P3 | Punto único de falla | Disponibilidad | Alto con SLA exigente | 3–6 semanas | Evaluar OpenShift, réplica de BD y almacenamiento duradero solo con capacidad y equipo aprobados. |

## CI/CD propuesto

**Inventario actual.** El repositorio contiene Dockerfiles, Compose y scripts manuales. No se encontraron definiciones de Jenkins, GitHub Actions, Azure DevOps, GitLab CI, Bamboo, Ansible, Terraform, Kubernetes u OpenShift. No se pudo comprobar si existe un pipeline externo.

[Workflow de CI para revisión](pipeline-ci-propuesto.yml). Es material de diseño almacenado fuera de `.github/workflows`. Debe activarse en un cambio separado, al versionar el lock de npm y homologar el runner. El primer cambio productivo debe incluir puesto de control de seguridad con lock Python, pip-audit, escaneo de secretos en historial y de imágenes, SBOM CycloneDX, pruebas Playwright en staging, firma y promoción por digest. Incorporar SonarQube con cobertura de módulos y umbral acordado para código nuevo. Publicación OCI, firma y aprobación ambiental requieren identidad de servicio con alcance mínimo y registro institucional.

**CD.** Pipeline de promoción: verificar firma/digest y evidencia → desplegar en staging con datos sintéticos → migración compatible ejecutada una sola vez → validar API, UI, PDF, recuperación y capacidad → aprobación del entorno prod y registro de cambio → promover exactamente los mismos digests → observar y detener o revertir. Guardar manifiesto de release, despliegue anterior, métricas y resultado. Implementar promoción con controlador GitOps o pipeline del municipio y credenciales delegadas de corta vida.

**Blue-green.** Para alojamientos compatibles, desplegar green con dos conjuntos de web/API y una BD compartida con migración expand/contract y almacenamiento común versionado, o mantener un solo conjunto escritor durante un cambio de datos. Calentar green por ruta privada, ejecutar smoke, cambiar tráfico en el balanceador y mantener blue durante observación. Revertir el peso a blue si fallan readiness o smoke, o si la tasa de 5xx excede 1% durante cinco minutos. Ajustar umbrales con línea base. La compatibilidad simultánea del esquema es un criterio de entrada de la reversa automática.

**Rolling update.** Reservar para web/API sin estado, almacenamiento compartido, probes y réplicas disponibles. Ejemplo de política inicial: `maxUnavailable: 0`, `maxSurge: 1`, drenaje y deadline de 10 min. Si el controlador agota el plazo o falla la validación, reponer automáticamente el digest estable y comprobar el tráfico. PostgreSQL no usa esta misma política. Para cambios irreversibles se congela escritura y el dueño decide recuperación o avance controlado.

**Compose monohost.** La primera entrega puede seguir el despliegue actual con ventana aprobada, respaldo consistente, imagen anterior por digest y migración compatible. Dos stacks independientes requieren nombres/puertos/volúmenes coordinados; los nombres fijos actuales dificultan blue-green directo.

## Cambio y operación ITIL v4

| Práctica | Registro y control |
|---|---|
| Habilitación del cambio | RFC con servicio, dueño, versión, dependencias, riesgo, ventana, prueba y autoridad aprobadora. Clasificar producción como cambio normal inicial. Aplicar procedimiento de emergencia para incidente activo. |
| Gestión de despliegues y versiones | QA firma regresión funcional, Seguridad firma riesgos residuales, Operaciones firma restore y SRE valida métricas. Líder de cambio decide continuar o abortar. |
| Incidentes | 502: revisar servicio, DNS de Docker y proxy. Fallos PDF: confirmar cola, fuentes, perfil y recursos; conservar DOCX. Bloqueo de DB: identificar sesión, proteger datos y evaluar escalación. Usar canal de incidentes y registro cronológico aprobado. |
| Problemas | Investigar causa con logs correlacionados, métricas, versión y evidencia preservada. Registrar errores conocidos de colisión de rutas, restore incompleto, saturación de conversión o proxy. |
| Configuración del servicio | CIs: repositorio, imágenes y digest, hosts/clúster, proxy y certificados, BD y esquema, almacenamiento, jobs de respaldo, políticas de secretos y monitores. Relacionar dueño, versión, ubicación, soporte y dependencias. |
| Disponibilidad y continuidad | Proponer SLO mensual inicial 99,9%, RPO ≤1 h y RTO ≤4 h como hipótesis a negociar. Backups diarios actuales no demuestran el RPO propuesto. Validar RPO con PITR y respaldo coordinado de archivos. Probar restauración periódicamente. |
| Capacidad y rendimiento | Medir concurrencia real, volumen anual, uso de disco, p95/p99 y tiempos DOCX/PDF. Dimensionar pool total por réplicas y presupuestos DB. Ejecutar carga controlada con dataset sintético y cola de conversión limitada. |

## Ventana y criterio de salida

Ventana inicial propuesta de dos horas fuera del horario de uso en America/Guayaquil, fecha por aprobar. T−7 días: RFC, aviso, inventario, acceso, evidencias y simulacro de reversa. T−1 día: validar imágenes por digest, estado de respaldos y baseline. T+0 a 20 min: confirmar salud, congelar escrituras si aplica y capturar set consistente. T+20 a 55 min: aplicar migración y desplegar. T+55 a 80 min: smoke, permisos, registro y descarga. T+80 a 100 min: observación. Reservar 20 min para retorno de tráfico y verificar si ese tiempo es realista tras el ensayo. Si restore excede la reserva, acordar ventana mayor y un punto de decisión más temprano.

**Pruebas de negocio.** Validar crear, editar, duplicar y anular informes, reutilizar el último número manteniendo separados sus documentos, año y fecha en Guayaquil, multisesión, permisos, pegado y eliminación de evidencias, búsquedas/paginación, catálogos, DOCX y PDF con logos/fuentes/firmas. Ensayar colisiones, cambios en evidencias tras generación, caída del conversor, conexión DB y restauración de datos previos a las migraciones.

**Reversa.** Abortar ante corrupción o referencias cruzadas, fallos de autorización, smoke fallido, migración fallida o degradación persistente. Reponer digest y configuración anterior cuando el esquema sea compatible. Con cambios de datos incompatibles: congelar escrituras, preservar evidencia y cambios posteriores a la copia, restaurar a un destino nuevo, reconciliar y conmutar con autorización del líder e Infraestructura. Conservar registro del TIME/RPO real y programar revisión posterior al cambio.
