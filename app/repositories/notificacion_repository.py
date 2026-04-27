"""Patrón Repositorio (Entrega 1) — abstrae el acceso a datos de Notificacion."""

from sqlalchemy.orm import Session
from app.models.notificacion import Notificacion


class NotificacionRepository:
    def __init__(self, db: Session):
        self.db = db

    def crear(self, notificacion: Notificacion) -> Notificacion:
        self.db.add(notificacion)
        self.db.commit()
        self.db.refresh(notificacion)
        return notificacion

    def listar_por_usuario(self, usuario_id: int) -> list[Notificacion]:
        return (
            self.db.query(Notificacion)
            .filter(Notificacion.usuario_id == usuario_id)
            .order_by(Notificacion.created_at.desc())
            .all()
        )

    def marcar_leida(self, notificacion_id: int) -> Notificacion | None:
        n = self.db.query(Notificacion).filter(Notificacion.id == notificacion_id).first()
        if n:
            n.leida = True
            self.db.commit()
            self.db.refresh(n)
        return n
