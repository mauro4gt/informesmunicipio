# Informe técnico de arquitectura y calidad

## Alcance y evidencia

Repositorio `mauro4gt/informesmunicipio`, rama remota `main`, SHA `d772f82b75a71cc4a73c26c131586a1f60c0df9b`. Árbol de trabajo limpio al comparar con el commit. El historial disponible contiene un commit atribuido a Marcelo Gallardo N. Esa atribución identifica el commit y se usa como única aproximación en el inventario de clases. La autoría real por componente queda indeterminada.

Revisión de código, manifiestos, migraciones, scripts, documentación y artefactos versionados. Comparé las dependencias resueltas de npm y las instaladas en el backend Cloud con sus bases de avisos. Medí complejidad Python con Radon y recorrí 45 módulos para buscar ciclos de importación explícita. Validé el flujo representativo con datos locales. El repositorio aporta evidencia del diseño y del despliegue previsto. Producción, balanceadores, certificados, inventario externo y repositorios adicionales quedan pendientes de verificación.

## Inventario

| Capa | Versiones y configuración observadas |
|---|---|
| UI | JavaScript JSX, React/React DOM ^18.3.1, React Router DOM ^6.28.0, Bootstrap ^5.3.3. Vite ^5.4.11 y plugin React ^4.3.4. Node 20 Alpine en Dockerfile. Node 24 en el build Cloud validado. |
| API | Python 3.12, FastAPI 0.115.6, Uvicorn 0.32.1, Pydantic 2.10.3, pydantic-settings 2.6.1 y python-multipart 0.0.12. OpenAPI se deriva de esquemas y rutas. |
| Datos | PostgreSQL 16 Alpine (16.16 local), SQLAlchemy 2.0.36, psycopg 3.2.3, Alembic 1.14.0 con cuatro migraciones. Sesión por solicitud y `pool_pre_ping`. |
| Identidad | Cuenta local, Passlib 1.7.4 con Argon2, python-jose 3.3.0 con JWT HS256 por defecto y duración configurable de 480 minutos. `sessionStorage` permite sesiones independientes por pestaña. |
| Documentos | python-docx 1.1.2, Pillow 11.0.0 y LibreOffice Writer headless 7.4.7.2 en la imagen auditada. Logo y fuentes Carlito/Liberation. Archivos en `documents`, rutas y metadatos en PostgreSQL. |
| Operación | Compose y tres servicios, Nginx 1.27 Alpine (1.27.5 local), Podman/Rocky o AlmaLinux 10 según documentación. `.env.example` declara URL, BD, identidad inicial, parámetros de numeración y `America/Guayaquil`. |
| Integraciones | API interna HTTP/JSON y formularios multipart. Los nombres de proyectos y las URLs son datos de informe. No se identificaron clientes de ArcGIS, SOAP, SIRECQ, LDAP/AD, Oracle o SQL Server. Tampoco se hallaron archivos de WildFly/JBoss, IIS, Tomcat o Kubernetes/OpenShift. |

Grupos REST: autenticación, usuarios, catálogos, informes, adjuntos, generación y descargas. `/health` verifica respuesta del proceso. El backend instala dependencias fijadas a primer nivel. El frontend tiene rangos y carece de lockfile versionado. Las imágenes se referencian mediante etiquetas mutables. Véanse los manifiestos [Python](../../backend/requirements.txt), [npm](../../frontend/package.json) y [Compose](../../docker-compose.yml).

## Diagramas

**Arquitectura lógica**

```mermaid
flowchart LR
  Usuario --> SPA["React: login, formulario, historial, catálogos y usuarios"]
  SPA --> API["FastAPI: REST y autorización"]
  API --> Negocio["Informes, numeración y respaldos operativos"]
  API --> Identidad["Usuarios y JWT"]
  Negocio --> ORM["SQLAlchemy / Alembic"]
  Negocio --> Render["python-docx / LibreOffice"]
  Identidad --> ORM
```

**Arquitectura física documentada**

```mermaid
flowchart TB
  Cliente["Navegador interno"] -->|"HTTP 80 en Compose"| N["Contenedor web: Nginx"]
  subgraph Host["Un host Podman según README"]
    N -->|"red gp_net / HTTP 8000"| A["Contenedor backend"]
    A -->|"5432 interno"| P["Contenedor PostgreSQL"]
    P --> V["Volumen postgres_data"]
    A --> D["Montajes documents y templates"]
  end
```

**Flujo de datos**

```mermaid
sequenceDiagram
  actor U as Operador
  participant W as React/Nginx
  participant A as FastAPI
  participant P as PostgreSQL
  participant F as Archivos / LibreOffice
  U->>W: Inicio de sesión
  W->>A: Credenciales
  A->>P: Buscar usuario activo
  A-->>W: JWT
  U->>W: Guardar informe y evidencias
  W->>A: Datos y adjuntos autenticados
  A->>P: Informe, contador y metadatos
  A->>F: Guardar adjuntos
  W->>A: Generar o descargar
  A->>F: Leer adjuntos y producir DOCX/PDF
  A-->>W: Archivo
```

**Dependencias entre módulos**

```mermaid
flowchart TD
  P["Páginas React"] --> J["services/api.js"]
  M["app/main"] --> R["routers"]
  R --> S["schemas"]
  R --> D["core/deps y core/database"]
  R --> O["models"]
  R --> N["services/numbering"]
  R --> X["services/docx_service"]
  R --> Y["services/pdf_service"]
  Y --> X
  D --> C["core/config"]
  N --> O
  O --> B["Base ORM"]
  A["Alembic"] --> O
```

## Diseño original y código

El trabajo original usa inyección de dependencias de FastAPI, sesión ORM por solicitud, esquemas DTO, un agregado de informe con hijos y un índice único parcial que hace cumplir el número activo. El contador usa bloqueo de fila y UPSERT de PostgreSQL. El render PDF aísla perfiles temporales de LibreOffice y conserva el DOCX como salida alternativa. La separación básica de capas y las cuatro migraciones son una base razonable para evolución incremental.

El [inventario de 33 clases](inventario-clases.csv) identifica propósito, atribución, impacto y riesgo. `LoginRequest` y `Obj` quedaron sin referencias Python fuera de su declaración. Conviene confirmar consumidores antes de retirar el primer DTO. Los esquemas In/Out y modelos ORM tienen campos similares por diseño. No encontré clases duplicadas confirmadas ni ciclos explícitos [en el alcance medido](evidencia/importaciones.txt).

| Símbolo | Medición / evaluación | Efecto y propuesta |
|---|---|---|
| `generate_docx` | 115 líneas físicas, CC 39, E | Mezcla layout, datos, adjuntos y guardado. Separar por secciones y almacenamiento con documentos dorados. La inserción de imágenes se repite y descarta errores silenciosamente. |
| `generate_pdf` | 52 líneas, CC 14, C | Combina regeneración, ejecución, reintentos, salida y limpieza. Separar adaptador y cola solo después de medir tiempos y recursos. |
| `subir_adjunto` | CC 8, B | Acopla HTTP, E/S de disco, validación y persistencia. Introducir validación de contenido y un contrato de almacenamiento con limpieza compensatoria. |
| `duplicar` / `_aplicar_hijos` | Duplicación del mapeo de campos e hijos | El clonado manual requiere actualizar múltiples sitios. Revisar si las evidencias deben copiarse según política documental. |
| `InformeForm` | 220 líneas, CC 14. El método submit tiene CC 13 | Concentra edición, catálogos, portapapeles y mutaciones. Extraer carga de evidencias y lógica de número. `Historial` duplica descargas y manejo de respuesta. |
| `_validar` y `_aplicar_hijos` | Rama `pass` sobre scripts de BD y parámetro `db` sin uso | Acordar cuándo una evidencia reemplaza los scripts. Eliminar incompletitudes y ajustar pruebas cuando la regla esté clara. |

Radon reportó 123 bloques Python incluyendo clases, pruebas y migraciones. [CSV completo](complejidad-python.csv) · [Salida Radon](evidencia/radon.json). Acoplamiento alto en los módulos que conocen rutas de disco, transacciones y HTTP simultáneamente. La numeración concentra reglas afines, aunque depende de PostgreSQL por diseño. SonarQube no se ejecutó: la tabla siguiente es revisión manual y los registros de Radon no equivalen a un quality gate de Sonar.
En JavaScript se estimó la complejidad de 185 funciones y callbacks mediante el AST de Babel, con base 1 más ramas, bucles, expresiones lógicas y bloques catch. Las funciones anidadas se cuentan por separado. [Complejidad JavaScript](complejidad-js.csv).

| Severidad | Tipo que se registraría en SonarQube | Ejemplo |
|---|---|---|
| Crítica condicionada | Hotspot / vulnerabilidad a validar | Valores sensibles predeterminados si se aplican en producción. |
| Alta | Bug | El nombre de archivo puede colisionar después de reutilizar número y proyecto. |
| Alta | Hotspot | Controles de autorización por informe y validación de cargas. |
| Media | Bug / code smell | Editar evidencias no actualiza las rutas de documentos ya generados. Límites del contador incoherentes con cuatro dígitos. |
| Media | Code smell | Flujo de DOCX complejo, consultas sin paginación y excepciones ocultas. |
| Baja | Code smell | Ayudantes sin referencia, configuración Nginx duplicada y copia `.bak`. |

## Hallazgos de consistencia y capacidad

1. **Alta. Colisión de archivos.** El índice parcial permite conservar informes anulados con el mismo número de un informe nuevo. El nombre DOCX se deriva de número y proyecto y el PDF hereda el nombre. Introducir identificador de informe y versión en la clave, escritura temporal/atómica y migración verificable de rutas. Si una colisión ya ocurrió, el documento original podría requerir restauración desde respaldo. [Migración](../../backend/alembic/versions/0002_release_numero_al_anular.py#L19) · [Render](../../backend/app/services/docx_service.py#L483).
2. **Alta. Recuperación débil.** Los respaldos de BD y archivos son independientes. El restore usa `psql` sin `ON_ERROR_STOP=1` y el downgrading de la unicidad puede fallar después de reutilizaciones. Ensayar restauraciones coordinadas hacia destinos nuevos, versionar los conjuntos y validar conteos, hashes y referencias. [Restauración](../../scripts/restore_db.sh#L24) · [Downgrade](../../backend/alembic/versions/0002_release_numero_al_anular.py#L29).
3. **Media. Estado y transacciones.** Cambiar adjuntos no invalida DOCX/PDF, persistencia y archivos quedan en transacciones distintas y guardar informe y evidencias usa peticiones separadas. Diseñar reconciliación, reintento y versionado con pruebas de fallos parciales. [Adjuntos](../../backend/app/routers/adjuntos.py#L38) · [Formulario](../../frontend/src/pages/InformeForm.jsx#L200).
4. **Media. Rango y fechas.** El contador admite hasta 999999, pero la entrada manual acepta cuatro dígitos. La fecha inicial de UI usa UTC y la operación declara Guayaquil. Probar cambio de día, cambio de año, agotamiento y concurrencia mixta. [Contador](../../backend/app/routers/informes.py#L73) · [Formulario](../../frontend/src/pages/InformeForm.jsx#L6).
5. **Media. Contención de capacidad.** Historial sin paginación y búsqueda con comodín inicial, render síncrono con reintentos, y arranque que migra y siembra por cada backend. Medir `EXPLAIN` con datos representativos, paginar con orden estable, separar migraciones y limitar concurrencia de conversión. [Informes](../../backend/app/routers/informes.py#L111) · [Imagen backend](../../backend/Dockerfile).

## Artefactos y limpieza propuesta

101 archivos versionados. No aparecen árboles de compilación `build`, `bin`, `obj`, `target`, `dist`, `release` ni bundles compilados. Hay 19 documentos de referencia (11 PDF y 8 DOCX), aproximadamente 12,6 MiB. Por nombre hay PDFs firmados. Validar clasificación, retención y permisos con el custodio sin redistribuir contenidos. Conservar logos y sentinelas por su función. Mantener `frontend/nginx.conf` como referencia canónica porque Docker lo copia. Proponer retiro de `nginx/nginx.conf` y `.bak` tras revisar procedimientos externos. Conservar el nuevo lockfile de npm en control de versiones cuando se apruebe.

[Propuesta de reglas adicionales](gitignore-propuesto.txt). Cualquier retirada histórica de documentos requiere coordinación con custodios del repositorio y de las copias.

## Observabilidad y capacidad

En el repositorio hay logs de Uvicorn, Nginx y aplicación y un endpoint de salud superficial. No se identificaron agentes/configuraciones para Datadog, Grafana, Prometheus, ELK o Splunk. Adoptar OpenTelemetry y un colector con exportación al destino corporativo aprobado. Usar Datadog APM si cuenta con cobertura institucional o Prometheus/Grafana para métricas y un destino aprobado para logs. Propagar ID de petición y `traceparent`, instrumentar proxy, API, PostgreSQL y cola/conversor y redactar token, credenciales y datos del informe. Agregar auditoría de actor, acción, informe, resultado y marca de tiempo con acceso restringido.

| Tablero / alerta inicial | Señal | Acción |
|---|---|---|
| Servicio | 5xx >1% durante 5 min y p95 API >750 ms durante 10 min, sujetos a línea base | Correlacionar despliegue, traces y errores por ruta. |
| Conversión | Fallos >2% durante 15 min o cola más antigua >5 min | Verificar workers, fuentes, espacio, límites y perfiles de LibreOffice. |
| Datos | Disco >80%, pool >80% sostenido, bloqueo y replicación retrasada donde aplique | Revisar limpieza, transacciones largas, réplicas y presupuesto de conexiones. |
| Continuidad | Antigüedad del último respaldo válido supera el RPO y falta de prueba periódica de restauración | Incidente de continuidad y restauración supervisada. |
| Seguridad | Ráfaga de fallos de login, cambios de permisos o anulaciones atípicas | Correlacionar en SIEM con eventos auditables. |
