"""
Router de Imágenes — endpoints para consulta y gestión de imágenes (FR-03, FR-05).
La bandeja de revisión del docente vive aquí.
"""

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_token_payload, require_roles
from app.repositories.imagen_repository import ImagenRepository
from app.schemas.imagen import ModeracionDecision
from app.services.servicio_moderacion import ServicioModeracion
from app.services.servicio_notificacion import ServicioNotificacion

router = APIRouter(prefix="/api/v1/imagenes", tags=["Imágenes (FR-03, FR-05)"])

_ROLES_MODERADOR = ("docente", "admin")


@router.get("/{imagen_id}/estado", summary="Consultar estado de moderación de una imagen")
def consultar_estado(
    imagen_id: int,
    payload: dict = Depends(get_token_payload),
    db: Session = Depends(get_db),
):
    resultado = ServicioModeracion(db).consultar_estado(imagen_id)
    if "error" in resultado:
        raise HTTPException(status_code=404, detail=resultado["error"])
    return resultado


@router.patch(
    "/{imagen_id}/decision",
    summary="Decisión manual del docente: APROBADA o RECHAZADA (FR-05)",
)
def decision_manual(
    imagen_id: int,
    body: ModeracionDecision,
    payload: dict = Depends(require_roles(*_ROLES_MODERADOR)),
    db: Session = Depends(get_db),
):
    svc_mod = ServicioModeracion(db)
    resultado = svc_mod.decision_manual(imagen_id, body.decision, body.motivo)
    if "error" in resultado:
        raise HTTPException(status_code=400, detail=resultado["error"])

    # Notificar al estudiante tras la decisión manual (Patrón Observer)
    imagen = ImagenRepository(db).buscar_por_id(imagen_id)
    if imagen:
        ServicioNotificacion(db).notificar(
            usuario_id=imagen.usuario_id,
            imagen_id=imagen_id,
            nombre_imagen=imagen.nombre,
            estado=body.decision,
            motivo=body.motivo,
        )

    return resultado


@router.get(
    "/revision/pendientes",
    summary="Bandeja de revisión del docente — imágenes pendientes o en revisión (FR-05)",
)
def listar_pendientes(
    payload: dict = Depends(require_roles(*_ROLES_MODERADOR)),
    db: Session = Depends(get_db),
):
    imagenes = ImagenRepository(db).listar_pendientes_revision()
    return {
        "total": len(imagenes),
        "imagenes": [
            {
                "id": img.id,
                "nombre": img.nombre,
                "usuario_id": img.usuario_id,
                "estado": img.estado,
                "nsfw_score": img.nsfw_score,
                "created_at": img.created_at,
            }
            for img in imagenes
        ],
    }


@router.get("/mis-imagenes", summary="Listar imágenes del usuario autenticado")
def mis_imagenes(
    payload: dict = Depends(get_token_payload),
    db: Session = Depends(get_db),
):
    usuario_id = int(payload["sub"])
    imagenes = ImagenRepository(db).listar_por_usuario(usuario_id)
    return {
        "total": len(imagenes),
        "imagenes": [
            {
                "id": img.id,
                "nombre": img.nombre,
                "estado": img.estado,
                "nsfw_score": img.nsfw_score,
                "created_at": img.created_at,
            }
            for img in imagenes
        ],
    }
