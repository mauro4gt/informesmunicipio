import logging

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.core.init_db import init_db
from app.routers import adjuntos, auth, catalogos, descargas, informes, usuarios

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
)

app = FastAPI(
    title="Generador de Informes de Paso a Producción",
    version="0.3.0",
)

allowed_origins = {
    settings.app_url.rstrip("/"),
    f"http://{settings.app_domain}",
    f"https://{settings.app_domain}",
    "http://localhost",
    "http://localhost:5173",
}

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o for o in allowed_origins if o],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router, prefix="/api")
app.include_router(usuarios.router, prefix="/api")
app.include_router(catalogos.router, prefix="/api")
app.include_router(informes.router, prefix="/api")
app.include_router(descargas.router, prefix="/api")
app.include_router(adjuntos.router, prefix="/api")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok", "service": "generador-produccion"}
