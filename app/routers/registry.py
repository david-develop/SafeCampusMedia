"""
Router del Service Registry — Patrón SOA #2 (Entrega 2)
Expone el catálogo de servicios para el equipo de desarrollo y herramientas de monitoreo.
"""

from fastapi import APIRouter, HTTPException
from app.registry.service_registry import get_all_services, get_service_by_name

router = APIRouter(prefix="/api/v1/registry", tags=["Service Registry (SOA)"])


@router.get("/servicios", summary="Listar todos los servicios registrados")
def listar_servicios():
    return {"total": len(get_all_services()), "servicios": get_all_services()}


@router.get("/servicios/{nombre}", summary="Obtener metadatos de un servicio por nombre")
def obtener_servicio(nombre: str):
    servicio = get_service_by_name(nombre)
    if not servicio:
        raise HTTPException(
            status_code=404,
            detail=f"Servicio '{nombre}' no encontrado. Consulta GET /api/v1/registry/servicios para ver el catálogo.",
        )
    return servicio
