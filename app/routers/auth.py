from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app.schemas.auth import LoginRequest, LoginResponse, UsuarioCreate
from app.services.servicio_auth import ServicioAuth

router = APIRouter(prefix="/api/v1/auth", tags=["Autenticación (FR-01)"])


@router.post("/login", response_model=LoginResponse, summary="Iniciar sesión")
def login(request: LoginRequest, db: Session = Depends(get_db)):
    resultado = ServicioAuth(db).autenticar(request.correo, request.clave)
    if "error" in resultado:
        raise HTTPException(status_code=401, detail=resultado["error"])
    return resultado


@router.post("/registro", status_code=201, summary="Registrar nuevo usuario")
def registro(request: UsuarioCreate, db: Session = Depends(get_db)):
    resultado = ServicioAuth(db).registrar_usuario(
        request.nombre, request.correo, request.clave, request.rol
    )
    if "error" in resultado:
        raise HTTPException(status_code=400, detail=resultado["error"])
    return resultado
