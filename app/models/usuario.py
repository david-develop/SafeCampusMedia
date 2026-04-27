from sqlalchemy import Column, Integer, String, DateTime
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.database import Base


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    correo = Column(String(200), unique=True, index=True, nullable=False)
    clave_hash = Column(String(200), nullable=False)
    # Roles: estudiante | docente | admin
    rol = Column(String(20), nullable=False, default="estudiante")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    imagenes = relationship("Imagen", back_populates="usuario")
    notificaciones = relationship("Notificacion", back_populates="usuario")
