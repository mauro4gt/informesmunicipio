"""Prueba de validación del número escrito manualmente.

Ejecutar dentro del contenedor backend:
    python -m tests.test_numero_manual
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.services.numbering import parse_numero


def main():
    assert parse_numero("PRD-PP-2026-0286") == (2026, 286)
    assert parse_numero(" PRD-PP-2026-0001 ") == (2026, 1)

    invalidos = ["286", "PRD-PP-2026-28", "PRD-PP-2026-028", "PRD-PP-2026-0000", "PRD-PP-26-0286", "PRD-PP-2026-0286X"]
    for numero in invalidos:
        try:
            parse_numero(numero)
        except ValueError:
            continue
        raise AssertionError(f"El número '{numero}' debería ser rechazado")

    print("OK: validación de número manual (PRD-PP-AAAA-NNNN).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
