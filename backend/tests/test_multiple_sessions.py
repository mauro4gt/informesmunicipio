"""Prueba de sesiones múltiples e independientes.

Ejecutar dentro del contenedor backend:
    python -m tests.test_multiple_sessions

Verifica que 10 inicios de sesión del mismo usuario generen tokens
distintos y que todos sigan siendo válidos al mismo tiempo.
"""
import os
import sys
import uuid

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from jose import jwt

from app.core.config import settings
from app.core.security import create_access_token


def main():
    usuario = f"usuario_{uuid.uuid4().hex[:8]}"
    cantidad = int(os.environ.get("PRUEBA_SESIONES", "10"))
    tokens = [create_access_token(subject=usuario) for _ in range(cantidad)]

    assert len(set(tokens)) == len(tokens), "Los tokens de sesiones distintas deben ser únicos"

    payloads = []
    for token in tokens:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.jwt_algorithm])
        assert payload.get("sub") == usuario, "El token no conserva el usuario correcto"
        assert payload.get("jti"), "El token debe tener un identificador de sesión (jti)"
        payloads.append(payload)

    jtis = [p["jti"] for p in payloads]
    assert len(set(jtis)) == len(jtis), "Cada sesión debe tener un jti distinto"

    print(f"OK: {len(tokens)} sesiones simultáneas válidas para '{usuario}'.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
