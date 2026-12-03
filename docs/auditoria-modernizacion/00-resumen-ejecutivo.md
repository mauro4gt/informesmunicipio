# Modernización de Informes de Paso a Producción

**Decisión solicitada.** Aprobar una primera etapa de saneamiento y pruebas. Conservar el flujo de informes y la arquitectura actual durante esa etapa. Evaluar OpenShift después de separar la generación documental y definir objetivos de recuperación con el dueño del servicio.

El repositorio implementa un servicio interno con React, FastAPI, PostgreSQL y LibreOffice. La base técnica funciona en desarrollo: se verificaron inicio de sesión, historial, numeración, diez sesiones simultáneas, diez asignaciones concurrentes y generación DOCX/PDF. El análisis corresponde a `main` en `d772f82b75a71cc4a73c26c131586a1f60c0df9b`, verificado el 3 de diciembre de 2026. Las condiciones de producción requieren validación con Operaciones.

| Prioridad | Hallazgo | Consecuencia para el servicio |
|---|---|---|
| Inmediata | La configuración admite claves y credenciales de reserva. El despliegue versionado escucha por HTTP. | Un entorno productivo con valores de reserva o sin un borde TLS efectivo comprometería autenticación y confidencialidad. |
| Inmediata | Los archivos se nombran con número y proyecto. El negocio permite reutilizar números anulados. | Dos informes pueden compartir una ruta y el documento de un informe histórico puede sobrescribirse. |
| Alta | Las dependencias auditadas tienen avisos publicados. Se encontraron 107 entradas en cinco paquetes Python, con duplicados, y cuatro paquetes npm señalados. | Se requiere actualización priorizada por superficie activa y pruebas de compatibilidad antes de promover nuevas imágenes. |
| Alta | Informes y evidencias se autorizan principalmente por sesión activa. Los respaldos de archivos y base se toman por separado. | La separación por rol o expediente y la recuperación completa dependen de controles que aún deben acordarse y probarse. |

**Propuesta de inversión.** Reservar inicialmente entre dos y cuatro semanas de trabajo para endurecimiento, regresión y primer despliegue controlado, sujeto a disponibilidad de Infraestructura, Seguridad y QA. Autorizar alta disponibilidad y migración de plataforma como un cambio posterior, con evidencias de capacidad y recuperación. Los criterios de aprobación incluyen cero colisiones documentales en pruebas, políticas de acceso acordadas, dependencias revisadas y una restauración ensayada con tiempos medidos.

[Informe técnico](01-informe-tecnico.md) · [Checklist de seguridad](02-checklist-seguridad.md) · [Plan de actualización y despliegue](03-plan-implementacion.md)
