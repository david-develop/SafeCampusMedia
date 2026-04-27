"""Patrón Repositorio (Entrega 1) — abstrae el acceso a datos de Imagen."""

from sqlalchemy.orm import Session
from typing import Optional
from app.models.imagen import Imagen


class ImagenRepository:
    def __init__(self, db: Session):
        self.db = db

    def crear(self, imagen: Imagen) -> Imagen:
        self.db.add(imagen)
        self.db.commit()
        self.db.refresh(imagen)
        return imagen

    def buscar_por_id(self, imagen_id: int) -> Optional[Imagen]:
        return self.db.query(Imagen).filter(Imagen.id == imagen_id).first()

    def actualizar_estado(
        self,
        imagen_id: int,
        estado: str,
        score: Optional[float] = None,
        motivo: Optional[str] = None,
    ) -> Optional[Imagen]:
        imagen = self.buscar_por_id(imagen_id)
        if not imagen:
            return None
        imagen.estado = estado
        if score is not None:
            imagen.nsfw_score = score
        if motivo is not None:
            imagen.motivo_rechazo = motivo
        self.db.commit()
        self.db.refresh(imagen)
        return imagen

    def listar_por_usuario(self, usuario_id: int) -> list[Imagen]:
        return self.db.query(Imagen).filter(Imagen.usuario_id == usuario_id).all()

    def listar_pendientes_revision(self) -> list[Imagen]:
        return (
            self.db.query(Imagen)
            .filter(Imagen.estado.in_(["PENDIENTE", "EN_REVISION"]))
            .all()
        )
