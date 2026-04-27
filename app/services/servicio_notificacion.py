"""
ServicioNotificacion — SOA Service + Patrón Observador (Entrega 1 y 2)
Notifica al usuario cuando cambia el estado de su imagen.

Requerimiento FR-06: notificar al estudiante con explicación educativa.
El patrón Observer permite que este servicio reaccione al cambio de estado
de forma desacoplada — la lógica de moderación no necesita conocerlo.
"""

from sqlalchemy.orm import Session

from app.models.notificacion import Notificacion
from app.repositories.notificacion_repository import NotificacionRepository

_MENSAJES: dict[str, str] = {
    "APROBADA": (
        "Tu imagen '{nombre}' fue aprobada y ya es visible en la plataforma. "
        "¡Gracias por contribuir a un ambiente digital seguro!"
    ),
    "RECHAZADA": (
        "Tu imagen '{nombre}' fue rechazada. Motivo: {motivo}. "
        "SafeCampus promueve un ambiente respetuoso e inclusivo. "
        "Recuerda revisar las políticas de la institución antes de publicar."
    ),
    "EN_REVISION": (
        "Tu imagen '{nombre}' está en revisión manual por un moderador. "
        "Recibirás una notificación cuando sea procesada."
    ),
    "PENDIENTE": (
        "Tu imagen '{nombre}' fue recibida y está en cola de moderación."
    ),
}


class ServicioNotificacion:
    def __init__(self, db: Session):
        self.repo = NotificacionRepository(db)

    def notificar(
        self,
        usuario_id: int,
        imagen_id: int,
        nombre_imagen: str,
        estado: str,
        motivo: str | None = None,
    ) -> dict:
        template = _MENSAJES.get(estado, "Estado de tu imagen actualizado: {estado}.")
        mensaje = template.format(
            nombre=nombre_imagen,
            motivo=motivo or "Contenido no apto para la plataforma",
            estado=estado,
        )
        notificacion = Notificacion(
            usuario_id=usuario_id,
            imagen_id=imagen_id,
            mensaje=mensaje,
        )
        creada = self.repo.crear(notificacion)
        return {
            "usuario_id": usuario_id,
            "mensaje": mensaje,
            "notificacion_id": creada.id,
        }

    def listar_notificaciones(self, usuario_id: int) -> list[Notificacion]:
        return self.repo.listar_por_usuario(usuario_id)

    def marcar_leida(self, notificacion_id: int) -> dict:
        n = self.repo.marcar_leida(notificacion_id)
        if not n:
            return {"error": "Notificación no encontrada"}
        return {"notificacion_id": notificacion_id, "leida": True}
