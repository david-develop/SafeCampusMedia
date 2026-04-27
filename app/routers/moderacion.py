"""
Router de Moderación — endpoint principal de la FachadaModeracion.

POST /api/v1/moderacion/imagen
  Orquesta el flujo completo: validar → NSFW → veredicto → notificar.
  El cliente solo conoce este endpoint (Service Broker → Facade).
"""

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_token_payload
from app.facade.fachada_moderacion import FachadaModeracion
from app.services.servicio_notificacion import ServicioNotificacion

router = APIRouter(prefix="/api/v1/moderacion", tags=["Moderación — FachadaModeracion"])


@router.post(
    "/imagen",
    summary="Subir imagen para moderación (flujo completo SOA)",
    description=(
        "Endpoint principal de la **FachadaModeracion**. "
        "Valida, clasifica con Cloudmersive, aplica veredicto y notifica al usuario."
    ),
)
async def moderar_imagen(
    file: UploadFile = File(..., description="Imagen JPG/PNG/GIF/WEBP, máx 3.5 MB"),
    payload: dict = Depends(get_token_payload),
    db: Session = Depends(get_db),
):
    contents = await file.read()
    tamano_mb = len(contents) / (1024 * 1024)
    usuario_id = int(payload["sub"])

    resultado = await FachadaModeracion(db).procesar_imagen(
        usuario_id=usuario_id,
        image_bytes=contents,
        filename=file.filename,
        tamano_mb=tamano_mb,
        content_type=file.content_type,
    )

    if "error" in resultado:
        http_status = resultado.pop("_http_status", 400)
        raise HTTPException(status_code=http_status, detail=resultado["error"])

    return resultado


@router.get(
    "/notificaciones",
    summary="Ver notificaciones del usuario autenticado",
)
def listar_notificaciones(
    payload: dict = Depends(get_token_payload),
    db: Session = Depends(get_db),
):
    usuario_id = int(payload["sub"])
    notificaciones = ServicioNotificacion(db).listar_notificaciones(usuario_id)
    return {
        "notificaciones": [
            {
                "id": n.id,
                "mensaje": n.mensaje,
                "leida": n.leida,
                "created_at": n.created_at,
            }
            for n in notificaciones
        ]
    }


@router.patch(
    "/notificaciones/{notificacion_id}/leida",
    summary="Marcar notificación como leída",
)
def marcar_leida(
    notificacion_id: int,
    payload: dict = Depends(get_token_payload),
    db: Session = Depends(get_db),
):
    resultado = ServicioNotificacion(db).marcar_leida(notificacion_id)
    if "error" in resultado:
        raise HTTPException(status_code=404, detail=resultado["error"])
    return resultado
