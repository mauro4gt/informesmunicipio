# Reproducción de la evidencia

- Python: ejecutar Radon con `radon cc -s -j backend/app backend/tests backend/alembic`. Se incluyen los bloques detectados, no una medición de cobertura de ejecución.
- Dependencias Python: tomar `python -m pip freeze` dentro de la imagen de backend y pasar el inventario a `pip-audit --no-deps --disable-pip -r python-instalado.txt --format json`. El JSON adjunto conserva identificadores, alias, versiones y correcciones. Se omitieron descripciones extensas de avisos.
- Dependencias npm: ejecutar `npm audit --json` desde una copia temporal de frontend con la resolución registrada. El lock adjunto sirve de evidencia. El manifiesto de la aplicación conserva sus rangos originales.
- Pruebas: la instancia Cloud usa una configuración auxiliar de Compose y Node 24 para compilar Vite. El resultado adjunto recoge smoke y pruebas unitarias o de integración ejecutadas con datos de desarrollo. En la validación inicial también se comprobó un DOCX con logo y su conversión a PDF por LibreOffice.
- SonarQube, análisis del sistema base de contenedores, validación del balanceador y restauraciones destructivas quedan fuera de los resultados ejecutados.
