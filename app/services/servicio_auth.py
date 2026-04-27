"""
ServicioAuth — SOA Service (Entrega 2)
Valida credenciales, emite y verifica tokens JWT.
Requerimiento FR-01: autenticación con roles (estudiante, docente, admin).
"""

from datetime import datetime, timedelta, timezone
from typing import Optional

import bcrypt
from jose import JWTError, jwt
from sqlalchemy.orm import Session

import app.config as config
from app.models.usuario import Usuario
from app.repositories.usuario_repository import UsuarioRepository


class ServicioAuth:
    def __init__(self, db: Session):
        self.repo = UsuarioRepository(db)

    # --- Contraseñas ---

    def hashear_clave(self, clave: str) -> str:
        return bcrypt.hashpw(clave.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")

    def verificar_clave(self, clave: str, clave_hash: str) -> bool:
        return bcrypt.checkpw(clave.encode("utf-8"), clave_hash.encode("utf-8"))

    # --- JWT ---

    def crear_token(self, usuario_id: int, rol: str) -> str:
        expire = datetime.now(timezone.utc) + timedelta(
            minutes=config.ACCESS_TOKEN_EXPIRE_MINUTES
        )
        payload = {"sub": str(usuario_id), "rol": rol, "exp": expire}
        return jwt.encode(payload, config.SECRET_KEY, algorithm=config.ALGORITHM)

    def validar_token(self, token: str) -> Optional[dict]:
        try:
            return jwt.decode(token, config.SECRET_KEY, algorithms=[config.ALGORITHM])
        except JWTError:
            return None

    # --- Casos de uso ---

    def autenticar(self, correo: str, clave: str) -> dict:
        usuario = self.repo.buscar_por_correo(correo)
        if not usuario:
            return {"error": "Usuario no encontrado"}
        if not self.verificar_clave(clave, usuario.clave_hash):
            return {"error": "Credenciales inválidas, inténtelo de nuevo"}
        token = self.crear_token(usuario.id, usuario.rol)
        return {
            "mensaje": "Inicio de sesión exitoso",
            "access_token": token,
            "token_type": "bearer",
            "usuario_id": usuario.id,
            "rol": usuario.rol,
        }

    def registrar_usuario(
        self, nombre: str, correo: str, clave: str, rol: str = "estudiante"
    ) -> dict:
        if self.repo.buscar_por_correo(correo):
            return {"error": "El correo ya está registrado"}
        usuario = Usuario(
            nombre=nombre,
            correo=correo,
            clave_hash=self.hashear_clave(clave),
            rol=rol,
        )
        creado = self.repo.crear(usuario)
        return {
            "mensaje": "Usuario registrado exitosamente",
            "usuario_id": creado.id,
            "rol": creado.rol,
        }
