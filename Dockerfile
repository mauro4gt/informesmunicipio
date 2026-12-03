FROM node:24-bookworm-slim AS frontend-build
WORKDIR /web
COPY frontend/package*.json ./
RUN --mount=type=secret,id=cloud_ca \
    if [ -f /run/secrets/cloud_ca ]; then export NODE_EXTRA_CA_CERTS=/run/secrets/cloud_ca; fi \
    && if [ -f package-lock.json ]; then npm ci --no-audit --maxsockets=4; \
       else npm install --no-audit --maxsockets=4; fi
COPY frontend/index.html frontend/vite.config.js ./
COPY frontend/src ./src
RUN npm run build

FROM python:3.12-slim-bookworm
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=America/Guayaquil \
    FRONTEND_DIR=/app/frontend \
    PORT=10000

RUN apt-get update \
    && apt-get install -y --no-install-recommends libreoffice-writer fonts-liberation fonts-crosextra-carlito tzdata \
    && rm -rf /var/lib/apt/lists/* \
    && useradd -m -u 1000 appuser \
    && install -d -o appuser -g appuser /app/documents

WORKDIR /app
COPY backend/requirements.txt .
RUN --mount=type=secret,id=cloud_ca \
    if [ -f /run/secrets/cloud_ca ]; then export PIP_CERT=/run/secrets/cloud_ca; fi \
    && pip install --no-cache-dir -r requirements.txt

COPY --chmod=755 backend/start-web.sh ./
COPY --chown=appuser:appuser backend/app ./app
COPY --chown=appuser:appuser backend/alembic ./alembic
COPY --chown=appuser:appuser backend/alembic.ini ./
COPY --chown=appuser:appuser templates ./templates
COPY --from=frontend-build /web/dist ./frontend

USER appuser
EXPOSE 10000
CMD ["./start-web.sh"]
