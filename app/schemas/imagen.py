from pydantic import BaseModel
from typing import Optional, Literal
from datetime import datetime


class ImagenResponse(BaseModel):
    id: int
    nombre: str
    usuario_id: int
    estado: str
    nsfw_score: Optional[float] = None
    motivo_rechazo: Optional[str] = None
    created_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class ModeracionDecision(BaseModel):
    decision: Literal["APROBADA", "RECHAZADA"]
    motivo: Optional[str] = None

    model_config = {
        "json_schema_extra": {
            "example": {"decision": "RECHAZADA", "motivo": "Contenido inapropiado detectado"}
        }
    }
