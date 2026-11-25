import logging

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.persona import Persona
from app.models.proyecto import Proyecto
from app.models.usuario import Usuario

logger = logging.getLogger(__name__)


def ensure_initial_admin() -> None:
    """Crea el administrador inicial desde .env si no existe."""
    db: Session = SessionLocal()
    try:
        existing = db.execute(
            select(Usuario).where(Usuario.username == settings.admin_username)
        ).scalar_one_or_none()
        if existing:
            logger.info("Usuario administrador inicial ya existe: %s", settings.admin_username)
            return
        admin = Usuario(
            username=settings.admin_username,
            nombre_completo=settings.admin_full_name,
            rol="Administrador",
            password_hash=get_password_hash(settings.admin_password),
            activo=True,
        )
        db.add(admin)
        db.commit()
        logger.info("Usuario administrador inicial creado: %s", settings.admin_username)
    except Exception:
        db.rollback()
        logger.exception("No se pudo crear/verificar el administrador inicial")
    finally:
        db.close()


def ensure_seed_catalogos() -> None:
    """Precarga catálogos mínimos (personas y proyectos) si están vacíos."""
    db: Session = SessionLocal()
    try:
        personas_count = db.execute(select(func.count()).select_from(Persona)).scalar_one()
        if personas_count == 0:
            personas = [
                Persona(nombre="Byron Orlando Carpio Zaquinaula", cargo=None, activo=True),
                Persona(nombre="Mauricio Cuadrado", cargo=None, activo=True),
                Persona(nombre="David Morocho", cargo=None, activo=True),
                Persona(nombre="Jhonnathan Castillo", cargo=None, activo=True),
                Persona(nombre="Andrés Paredes", cargo=None, activo=True),
                Persona(nombre="Cristian Jácome", cargo=None, activo=True),
                Persona(nombre="César Fernando Jácome Mármol", cargo=None, activo=True),
                Persona(nombre="Irma Paola Silva Paguay", cargo=None, activo=True),
            ]
            db.add_all(personas)
            logger.info("Precarga de personas realizada (%s registros)", len(personas))

        nombres_proyectos = [
            "APP_QUITO","CORE_TRIBUTARIO","DMMQ_SERVICIOS_PERSONAS","DMT","LUAE",
            "MDMQ_AGENDA_CULTURAL","MDMQ_ALFRESCO","MDMQ_API_KEYCLOAK","MDMQ_API_KEYCLOAK_PERSONAS",
            "MDMQ_APP_CONTROL_ASISTENCIA","MDMQ_APP_MOVIL","MDMQ_APP_QUITO","MDMQ_APP_SALUD_MENTAL",
            "MDMQ_BIENES_INMUEBLES","MDMQ_CERVUS","MDMQ_CIUDADANO_360","MDMQ_CMI","MDMQ_CODIGO_MUNICIPAL",
            "MDMQ_DMT","MDMQ_FIDI","MDMQ_HABITABILIDAD","MDMQ_INTEGRACION_ZKBIOTIME_2026_001","MDMQ_INVEST",
            "MDMQ_LOGIN_PAM_V2","MDMQ_LUAE","MDMQ_MEDIACION","MDMQ_PATENTES","MDMQ_PERSONAS","MDMQ_PORTALQI",
            "MDMQ_PROCURADURIA","MDMQ_PSM","MDMQ_PSM_2","MDMQ_PUCA","MDMQ_REMETFU","MDMQ_SAO","MDMQ_SEDU",
            "MDMQ_SEGURIDAD_ACCESO","MDMQ_SFC","MDMQ_SGESOSFT","MDMQ_SIDEPRO","MDMQ_SIGEN","MDMQ_SIGESOSFT",
            "MDMQ_SIRECQ","MDMQ_SIRECQ_EMISION","MDMQ_SIRECQ_UNIFICADO","MDMQ_SIREM","MDMQ_SIRIS","MDMQ_SKELTA",
            "MDMQ_SLUM","MDMQ_SMSR","MDMQ_SUIM","MDMQ_TRAMITES","MDMQ_VALIDADOR","MDMQ_WEB_CONSULTA_RECAUDACION",
            "MDMQ_WEB_CONSULTAS_RECAUDACION","MDMQ_WEB_SLUM","SGDTIC_SGIC","SGIC","SLUM","WEB_SLUM",
        ]
        existentes = {n for n in db.execute(select(Proyecto.nombre)).scalars().all()}
        faltantes = [Proyecto(nombre=n, activo=True) for n in nombres_proyectos if n not in existentes]
        if faltantes:
            db.add_all(faltantes)
            logger.info("Precarga de proyectos realizada (%s registros nuevos)", len(faltantes))

        db.commit()
    except Exception:
        db.rollback()
        logger.exception("No se pudo realizar la precarga de catálogos")
    finally:
        db.close()


def init_db() -> None:
    ensure_initial_admin()
    ensure_seed_catalogos()
