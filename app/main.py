"""
SafeCampus Media — Backend API
Arquitectura: SOA + Capas + Patrones (Facade, Observer, Repository)
Framework: FastAPI
"""

from fastapi import FastAPI

import app.models  # noqa: F401 — asegura que todos los modelos sean registrados con SQLAlchemy
from app.database import Base, engine
from app.routers import auth, imagenes, moderacion, registry

# Crea las tablas en la base de datos al iniciar (SQLite lo hace automático)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="SafeCampus Media API",
    description=(
        "Plataforma de moderación automática de contenido NSFW para entornos académicos.\n\n"
        "**Arquitectura**: SOA (Service-Oriented Architecture) + Capas\n\n"
        "**Patrones implementados**:\n"
        "- `Service Facade` (FachadaModeracion): orquesta el flujo completo\n"
        "- `Service Registry`: catálogo centralizado de servicios\n"
        "- `Service Broker`: JWT + RBAC centralizado en `dependencies.py`\n"
        "- `Repository`: abstracción de acceso a datos\n"
        "- `Observer`: notificaciones desacopladas al cambiar estado\n\n"
        "**Servicios SOA**: ServicioAuth · ServicioImageUpload · "
        "ServicioClasificacionNSFW · ServicioModeracion · ServicioNotificacion"
    ),
    version="1.0.0",
    contact={"name": "Grupo 30 — Arquitectura de Software", "email": "dperaltar@poligran.edu.co"},
)

app.include_router(auth.router)
app.include_router(moderacion.router)
app.include_router(imagenes.router)
app.include_router(registry.router)


@app.get("/", tags=["Health Check"])
def health():
    return {
        "status": "ok",
        "app": "SafeCampus Media",
        "version": "1.0.0",
        "docs": "/docs",
    }
