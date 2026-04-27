from sqlalchemy import Column, Integer, String, Float, DateTime, ForeignKey, Text
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Imagen(Base):
    __tablename__ = "imagenes"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(200), nullable=False)
    usuario_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    # Estados (FR-03): PENDIENTE | EN_REVISION | APROBADA | RECHAZADA
    estado = Column(String(20), nullable=False, default="PENDIENTE")
    nsfw_score = Column(Float, nullable=True)
    motivo_rechazo = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    usuario = relationship("Usuario", back_populates="imagenes")
    notificaciones = relationship("Notificacion", back_populates="imagen")
