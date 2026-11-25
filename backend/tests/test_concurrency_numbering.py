"""Prueba de concurrencia para la numeración automática de informes.

Ejecutar dentro del contenedor backend (con acceso a la BD):
    python -m tests.test_concurrency_numbering

Verifica que N asignaciones concurrentes produzcan números únicos y consecutivos
usando SELECT ... FOR UPDATE sobre la tabla contadores.
"""
import concurrent.futures
import os
import sys
from datetime import date

# Permitir ejecución como script desde /app
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker

from app.core.config import settings
from app.core.database import Base
import app.models  # noqa: F401
from app.models.informe import Informe
from app.services.numbering import allocate_numero


def make_engine():
    return create_engine(settings.database_url, pool_pre_ping=True, pool_size=20, max_overflow=20)


def allocate_one(idx, anio, fecha):
    engine = make_engine()
    Session = sessionmaker(bind=engine, autocommit=False, autoflush=False)
    db = Session()
    try:
        with db.begin():
            numero, a, sec = allocate_numero(db, fecha)
            # Insertar un informe mínimo para validar unicidad real en BD
            informe = Informe(
                numero=numero,
                anio=a,
                secuencial=sec,
                tipo_intervencion="Requerimiento",
                fecha_informe=fecha,
                proyecto_nombre=f"PROY_CONC_{idx}",
                incluye_aplicativo=True,
                incluye_base_datos=False,
                resultado_final="LIBERADO EN PRODUCCIÓN",
                estado="Generado",
            )
            db.add(informe)
        return {"ok": True, "numero": numero, "secuencial": sec}
    except Exception as e:
        try:
            db.rollback()
        except Exception:
            pass
        return {"ok": False, "error": repr(e)}
    finally:
        db.close()
        engine.dispose()


def main():
    workers = int(os.environ.get("CONCURRENCY_WORKERS", "10"))
    target_year = int(os.environ.get("CONCURRENCY_YEAR", "2099"))
    fecha = date(target_year, 1, 15)

    engine = make_engine()
    # Limpieza de datos de prueba previos para idempotencia
    with engine.begin() as conn:
        conn.execute(text("DELETE FROM informes WHERE proyecto_nombre LIKE 'PROY_CONC_%' AND anio = :a"), {"a": target_year})
        conn.execute(text("DELETE FROM contadores WHERE anio = :a"), {"a": target_year})
    engine.dispose()

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as ex:
        futures = [ex.submit(allocate_one, i, target_year, fecha) for i in range(workers)]
        for f in concurrent.futures.as_completed(futures):
            results.append(f.result())

    errors = [r for r in results if not r.get("ok")]
    numeros = [r["numero"] for r in results if r.get("ok")]
    secuenciales = sorted([r["secuencial"] for r in results if r.get("ok")])

    print(f"Trabajadores: {workers}")
    print(f"Exitosos: {len(numeros)}  Errores: {len(errors)}")
    if errors:
        for e in errors:
            print("ERROR:", e)

    assert len(errors) == 0, f"Hubo errores en asignación concurrente: {errors}"
    assert len(numeros) == workers, f"Se esperaban {workers} números, se obtuvieron {len(numeros)}"
    assert len(set(numeros)) == workers, "Se detectaron números duplicados"
    assert secuenciales == list(range(1, workers + 1)), f"Secuenciales no consecutivos: {secuenciales}"

    esperado_prefijo = f"{settings.report_prefix}-{target_year}-"
    assert all(n.startswith(esperado_prefijo) for n in numeros), "Formato/prefijo inesperado"

    print("Números asignados (ordenados):")
    for n in sorted(numeros):
        print(" ", n)

    # Verificación final en BD
    engine = make_engine()
    with engine.begin() as conn:
        count_inf = conn.execute(
            text("SELECT count(*) FROM informes WHERE anio = :a AND proyecto_nombre LIKE 'PROY_CONC_%'"),
            {"a": target_year},
        ).scalar_one()
        ultimo = conn.execute(text("SELECT ultimo_numero FROM contadores WHERE anio = :a"), {"a": target_year}).scalar_one()
        # Limpieza
        conn.execute(text("DELETE FROM informes WHERE proyecto_nombre LIKE 'PROY_CONC_%' AND anio = :a"), {"a": target_year})
        conn.execute(text("DELETE FROM contadores WHERE anio = :a"), {"a": target_year})
    engine.dispose()

    assert count_inf == workers, f"Conteo en BD inesperado: {count_inf}"
    assert ultimo == workers, f"Contador en BD inesperado: {ultimo}"

    print("OK: concurrencia verificada (sin duplicados, secuencia consecutiva, contador consistente).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
