"""
ServicioModeracion — SOA Service (Entrega 2)
Aplica el veredicto de moderación sobre una imagen y gestiona decisiones manuales.

Requerimientos cubiertos:
  FR-03 — Estados: PENDIENTE | EN_REVISION | APROBADA | RECHAZADA
  FR-04 — Guardar score NSFW
  FR-05 — Decisión manual del docente (Aprobar/Rechazar con motivo)
  NFR-06 — Si Cloudmersive no está disponible → EN_REVISION
"""

from typing import Optional
from sqlalchemy.orm import Session

import app.config as config
from app.repositories.imagen_repository import ImagenRepository


class ServicioModeracion:
    def __init__(self, db: Session):
        self.repo = ImagenRepository(db)

    def determinar_estado(self, score: float) -> str:
        if score >= config.NSFW_REJECT_THRESHOLD:
            return "RECHAZADA"
        if score >= config.NSFW_REVIEW_THRESHOLD:
            return "EN_REVISION"
        return "APROBADA"

    def aplicar_veredicto(
        self,
        imagen_id: int,
        score: float,
        cloudmersive_disponible: bool,
    ) -> dict:
        if not cloudmersive_disponible:
            estado = "EN_REVISION"
            motivo = "Clasificación pendiente: servicio externo no disponible"
            score_guardado = None
        else:
            estado = self.determinar_estado(score)
            motivo = "Contenido NSFW detectado" if estado == "RECHAZADA" else None
            score_guardado = score

        self.repo.actualizar_estado(imagen_id, estado, score_guardado, motivo)
        return {
            "imagen_id": imagen_id,
            "estado": estado,
            "score": score_guardado,
            "motivo": motivo,
        }

    def consultar_estado(self, imagen_id: int) -> dict:
        imagen = self.repo.buscar_por_id(imagen_id)
        if not imagen:
            return {"error": "Imagen no encontrada"}
        return {
            "imagen_id": imagen.id,
            "estado": imagen.estado,
            "score": imagen.nsfw_score,
            "motivo": imagen.motivo_rechazo,
        }

    def decision_manual(
        self, imagen_id: int, decision: str, motivo: Optional[str] = None
    ) -> dict:
        if decision not in ("APROBADA", "RECHAZADA"):
            return {"error": "Decisión inválida. Use APROBADA o RECHAZADA"}
        imagen = self.repo.actualizar_estado(imagen_id, decision, motivo=motivo)
        if not imagen:
            return {"error": "Imagen no encontrada"}
        return {"imagen_id": imagen_id, "estado": decision, "motivo": motivo}
