"""
FachadaModeracion — Patrón SOA #1: Service Facade (Entrega 2)

Orquesta de forma transparente el flujo completo de moderación:
  1. Validar imagen (ServicioImageUpload)
  2. Clasificar contenido NSFW (ServicioClasificacionNSFW → Cloudmersive)
  3. Aplicar veredicto de moderación (ServicioModeracion)
  4. Notificar al usuario (ServicioNotificacion)

El consumidor (router) solo interactúa con este único punto de entrada.
Si Cloudmersive falla, el Circuit Breaker implícito asigna EN_REVISION (NFR-06).
"""

from sqlalchemy.orm import Session

from app.models.imagen import Imagen
from app.services.servicio_image_upload import ServicioImageUpload
from app.services.servicio_clasificacion_nsfw import ServicioClasificacionNSFW
from app.services.servicio_moderacion import ServicioModeracion
from app.services.servicio_notificacion import ServicioNotificacion


class FachadaModeracion:
    def __init__(self, db: Session):
        self.db = db
        self.svc_upload = ServicioImageUpload()
        self.svc_nsfw = ServicioClasificacionNSFW()
        self.svc_moderacion = ServicioModeracion(db)
        self.svc_notificacion = ServicioNotificacion(db)

    async def procesar_imagen(
        self,
        usuario_id: int,
        image_bytes: bytes,
        filename: str,
        tamano_mb: float,
        content_type: str | None = None,
    ) -> dict:
        # Paso 1 — Validar imagen (tamaño y tipo)
        validacion = self.svc_upload.validar(filename, tamano_mb, content_type)
        if not validacion["valido"]:
            return {"error": validacion["error"], "_http_status": 413}

        # Paso 2 — Registrar imagen como PENDIENTE
        imagen = Imagen(nombre=filename, usuario_id=usuario_id, estado="PENDIENTE")
        self.db.add(imagen)
        self.db.commit()
        self.db.refresh(imagen)

        # Paso 3 — Clasificación NSFW (Cloudmersive)
        resultado_nsfw = await self.svc_nsfw.clasificar(image_bytes, filename)

        # Paso 4 — Veredicto de moderación
        # NFR-06: si Cloudmersive no responde → EN_REVISION
        disponible = resultado_nsfw.get("disponible", False)
        score = resultado_nsfw.get("score", 0.0) if disponible else 0.0
        veredicto = self.svc_moderacion.aplicar_veredicto(
            imagen.id, score, cloudmersive_disponible=disponible
        )

        # Paso 5 — Notificar al usuario (Patrón Observer)
        self.svc_notificacion.notificar(
            usuario_id=usuario_id,
            imagen_id=imagen.id,
            nombre_imagen=filename,
            estado=veredicto["estado"],
            motivo=veredicto.get("motivo"),
        )

        estado = veredicto["estado"]
        motivo = veredicto.get("motivo")
        mensaje = f"Tu imagen fue {estado.lower()}."
        if motivo:
            mensaje += f" Motivo: {motivo}"

        return {
            "imagen_id": imagen.id,
            "estado": estado,
            "score": veredicto.get("score"),
            "mensaje": mensaje,
        }
