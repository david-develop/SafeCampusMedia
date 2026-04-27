from pydantic import BaseModel
from typing import Literal


class LoginRequest(BaseModel):
    correo: str
    clave: str

    model_config = {
        "json_schema_extra": {
            "example": {"correo": "estudiante@campus.com", "clave": "abcdef"}
        }
    }


class LoginResponse(BaseModel):
    mensaje: str
    access_token: str
    token_type: str
    usuario_id: int
    rol: str


class UsuarioCreate(BaseModel):
    nombre: str
    correo: str
    clave: str
    rol: Literal["estudiante", "docente", "admin"] = "estudiante"

    model_config = {
        "json_schema_extra": {
            "example": {
                "nombre": "Juan Pérez",
                "correo": "juan@campus.com",
                "clave": "segura123",
                "rol": "estudiante",
            }
        }
    }
