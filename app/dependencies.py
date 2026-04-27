"""
Patrón SOA #3: Service Broker — dependencias de seguridad compartidas.

Centraliza la validación del token JWT y el control de acceso por roles (RBAC).
Todos los endpoints protegidos usan estas dependencias en lugar de replicar la lógica.
"""

from typing import Optional

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.database import get_db
from app.services.servicio_auth import ServicioAuth

_bearer_scheme = HTTPBearer(auto_error=False)


def get_token_payload(
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(_bearer_scheme),
    db: Session = Depends(get_db),
) -> dict:
    """Valida el token JWT y retorna el payload. Lanza 401 si es inválido."""
    if not credentials:
        raise HTTPException(status_code=401, detail="Token de autorización requerido")
    payload = ServicioAuth(db).validar_token(credentials.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Token inválido o expirado")
    return payload


def require_roles(*roles: str):
    """Fábrica de dependencias que restringe el acceso por rol (RBAC)."""

    def _check(payload: dict = Depends(get_token_payload)) -> dict:
        if payload.get("rol") not in roles:
            raise HTTPException(
                status_code=403,
                detail=f"Acceso restringido. Roles permitidos: {', '.join(roles)}",
            )
        return payload

    return _check
