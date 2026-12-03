# Checklist de seguridad OWASP y CIS

Estados: **corregir** (evidencia en el repositorio), **validar** (depende de ambiente, alcance o política), **control observado** (presente en el código revisado). Evaluación estática defensiva. No certifica cumplimiento ni enumera cada control obligatorio del benchmark corporativo.

| Control | Estado | Criterio de cierre |
|---|---|---|
| OWASP A01 Control de acceso | Corregir/validar | `usuarios`, modificación de catálogos y contador requieren administrador. Informes, adjuntos y descargas verifican sesión activa; acordar roles, propietario/unidad y autorización sobre objetos para lectura, edición, anulación, exportación y borrado. Probar matriz de permisos con fixtures. |
| A02 Criptografía y TLS | Corregir/validar | Compose publica HTTP 80. La terminación externa y certificados se desconocen. Inventariar flujos, aceptar TLS 1.2/1.3 y comprobar SAN, cadena, vencimiento, HTTP a HTTPS y HSTS después de habilitar TLS. Evaluar TLS PostgreSQL y cifrado en reposo de BD, documentos y backups. |
| A03 SQL Injection | Control observado | ORM y parámetros enlazados. La interpolación de patrones ILIKE modifica semántica de comodines, pero SQLAlchemy enlaza los valores. Validar consultas nuevas, longitud y rendimiento. |
| A03 Command Injection / XSS | Control observado/validar | LibreOffice recibe lista de argumentos sin shell, con perfil temporal. React interpola texto y no se detectó `dangerouslySetInnerHTML`. Aislar conversor, validar entradas y acordar CSP. `sessionStorage` es accesible al JS del mismo origen. |
| CSRF / SSRF | Validar | El API utiliza Bearer explícito y las URLs de informe son campos de datos. No se detectó cliente HTTP servidor asociado a esos campos. Evaluar superficies futuras y añadir protección CSRF/SameSite si se adoptan cookies, con prueba de sesiones por pestaña. |
| A04 Diseño inseguro | Corregir | Adjuntos se aceptan por extensión antes de escribir el contenido. Verificar formato por decodificación, limitar bytes, píxeles, cantidad y cuotas. Validar nombres, claves y transacciones de almacenamiento. Agregar independencia de documentos históricos. |
| A05 Configuración | Corregir | Configuración versionada y respuesta local carecen de una política de headers. Definir CSP, `nosniff`, `frame-ancestors`, Referrer-Policy y cache-control para datos autenticados. Restringir documentación API según necesidades. Evitar rutas internas y excepciones crudas en JSON. |
| A06 Componentes vulnerables | Corregir | Revisar resultados y aplicabilidad del apartado siguiente. Exigir lockfiles, SBOM, escaneo de imágenes y reconstrucción planificada. |
| A07 Autenticación | Corregir | El código acepta credenciales de arranque y clave JWT por defecto. Rechazar valores de ejemplo en perfiles productivos, retirar credenciales de reserva en scripts, rotar con control de expiración y añadir limitación de intentos. El cambio de contraseña no revoca JWT por sí solo. Definir cierre por pestaña y revocación central sin romper multisesión. |
| A08 Integridad y suministro | Corregir | Firmar imágenes y verificar por digest, proteger ramas, revisar acciones fijadas por SHA y confirmar backup/restore coordinados antes de promover. |
| A09 Registro y monitoreo | Corregir | Registrar actor, evento, objeto y resultado para mutaciones sensibles. Aplicar retención, acceso mínimo y correlación sin guardar tokens ni datos de informes en logs. |
| A10 Egreso | Validar | Aplicar política de red de mínimo acceso para API y conversor. Si se agregan integraciones, cerrar destinos y validar DNS, redirecciones y tiempo de espera. |
| CIS host y contenedores | Validar | Verificar hardening Podman/SO, SELinux Enforcing, parches, usuario restringido, ausencia de privilegios y socket del motor en contenedores, capabilities, rootfs de solo lectura donde sea viable y límites CPU/memoria/PID. Aplicar CIS Kubernetes/OpenShift del entorno si se migra. |
| CIS PostgreSQL | Validar | Verificar roles separados, reglas `pg_hba.conf`, autenticación SCRAM, cifrado, accesos administrativos trazables, retención y recuperación. Mantener puerto de BD interno. |
| Gestión de secretos | Corregir | Elegir gestor institucional. HashiCorp Vault en entorno híbrido, Azure Key Vault en Azure, AWS Secrets Manager en AWS. Usar identidad de carga, controles de acceso y rotación. Mantener configuración de ejemplo sin valores operativos. No se confirmó una credencial productiva expuesta. Validar historial y configuración externa con el custodio. |

Evidencias de código: [autorización](../../backend/app/core/deps.py#L14), [autenticación](../../backend/app/routers/auth.py#L18), [configuración](../../backend/app/core/config.py#L12), [adjuntos](../../backend/app/routers/adjuntos.py#L35), [conversión](../../backend/app/services/pdf_service.py#L18), [Nginx](../../frontend/nginx.conf#L15).

## Dependencias y casos de aceptación

**Python.** `pip-audit` devolvió 107 entradas en cinco paquetes del contenedor. Hay 74 pares distintos de paquete e identificador de aviso, con posibles alias adicionales. Ejemplos del catálogo: CVE-2024-33663/33664 en python-jose 3.3.0, CVE-2024-53981 en python-multipart 0.0.12, CVE-2025-54121/62727 en Starlette 0.41.3 y CVE-2026-25990 en Pillow 11.0.0. `ecdsa` 0.19.2 tiene aviso sin versión corregida en el resultado. Revisar alcance de algoritmos usados y considerar retirar la dependencia transitiva. [Resultado con identificadores y versiones corregidas](evidencia/pip-audit.json) · [Inventario instalado](evidencia/python-instalado.txt).

**JavaScript.** `npm audit` reportó cuatro paquetes afectados, dos de severidad alta y dos moderada: Vite 5.4.21, esbuild 0.21.5, react-router y react-router-dom 6.30.6. Ejemplos: GHSA-4w7w-66w2-5vf9, GHSA-67mh-4wv8-2f99 y GHSA-x8j4-g9rr-8j87. Vite y esbuild corresponden al build/desarrollo. La imagen final sirve estáticos con Nginx. Los avisos específicos de SSR requieren evaluación de aplicabilidad en una SPA CSR. [Resultado y enlaces de avisos](evidencia/npm-audit.json) · [Lock de la resolución auditada](evidencia/npm-resolucion-auditada.json).

Los conteos son de catálogos en la fecha de ejecución. La exposición del despliegue real, librerías del SO, imágenes, firmas, credenciales externas y certificados quedan pendientes de inventario y escaneo autorizado de infraestructura.

- [ ] Matriz de pruebas de usuarios activos, desactivados, administrador, técnico y ámbito por expediente aprobada por negocio.
- [ ] Evidencia de TLS, headers, permisos efectivos, etiquetas de seguridad y gestión de secretos validada en staging.
- [ ] Avisos altos/críticos aplicables corregidos o con excepción del dueño, compensación y vencimiento.
- [ ] Restringir Vite al entorno de desarrollo y validar límites de subida y conversión sin datos reales.
- [ ] Escaneo de secretos, SCA, SBOM e imágenes reproducible en CI, con resultados adjuntos a la solicitud de cambio.
- [ ] Verificación de respaldo cifrado, consistencia de archivos/BD y tiempos de restauración.
