"""
Service Registry — Patrón SOA #2 (Entrega 2)

Catálogo centralizado de todos los servicios de SafeCampus Media,
similar al rol de UDDI en arquitecturas SOA empresariales.

Permite:
  - Descubrir qué servicios existen y cómo invocarlos.
  - Evitar endpoints duplicados.
  - Controlar versiones, roles autorizados y políticas de uso.
"""

from typing import Any

_REGISTRY: list[dict[str, Any]] = [
    {
        "nombre": "ServicioAuth",
        "descripcion": "Autenticación con roles y emisión de JWT",
        "url": "/api/v1/auth/login",
        "metodo": "POST",
        "version": "1.0",
        "roles_autorizados": ["public"],
        "limite_uso": "100 req/min",
    },
    {
        "nombre": "ServicioRegistro",
        "descripcion": "Registro de nuevos usuarios",
        "url": "/api/v1/auth/registro",
        "metodo": "POST",
        "version": "1.0",
        "roles_autorizados": ["public"],
        "limite_uso": "20 req/min",
    },
    {
        "nombre": "ServicioImageUpload",
        "descripcion": "Carga y validación de imágenes (máx 3.5 MB, JPG/PNG/GIF/WEBP)",
        "url": "/api/v1/moderacion/imagen",
        "metodo": "POST",
        "version": "1.0",
        "roles_autorizados": ["estudiante", "docente", "admin"],
        "limite_uso": "10 req/min",
    },
    {
        "nombre": "ServicioClasificacionNSFW",
        "descripcion": "Clasificación NSFW vía Cloudmersive (fachada interna, 20 calls/imagen)",
        "url": "interno — no expuesto directamente",
        "metodo": "POST",
        "version": "1.0",
        "roles_autorizados": ["sistema"],
        "limite_uso": "3 req/min (limitado por Cloudmersive)",
    },
    {
        "nombre": "ServicioModeracion",
        "descripcion": "Consulta de estado y decisión manual de moderación",
        "url": "/api/v1/imagenes/{imagen_id}/estado  |  /api/v1/imagenes/{imagen_id}/decision",
        "metodo": "GET / PATCH",
        "version": "1.0",
        "roles_autorizados": ["docente", "admin"],
        "limite_uso": "50 req/min",
    },
    {
        "nombre": "ServicioNotificacion",
        "descripcion": "Notificaciones al usuario sobre el estado de sus imágenes",
        "url": "/api/v1/notificaciones",
        "metodo": "GET",
        "version": "1.0",
        "roles_autorizados": ["estudiante", "docente", "admin"],
        "limite_uso": "100 req/min",
    },
    {
        "nombre": "FachadaModeracion",
        "descripcion": "Endpoint principal SOA: orquesta upload → NSFW → moderación → notificación",
        "url": "/api/v1/moderacion/imagen",
        "metodo": "POST",
        "version": "1.0",
        "roles_autorizados": ["estudiante", "docente", "admin"],
        "limite_uso": "10 req/min",
    },
]


def get_all_services() -> list[dict]:
    return _REGISTRY


def get_service_by_name(nombre: str) -> dict | None:
    return next((s for s in _REGISTRY if s["nombre"] == nombre), None)
