"""
ServicioImageUpload — SOA Service (Entrega 2)
Valida tipo y tamaño de imagen antes de procesarla.
Requerimiento FR-02: rechazar imágenes > 3.5 MB.
"""

import app.config as config

TIPOS_PERMITIDOS = {"image/jpeg", "image/png", "image/gif", "image/webp"}


class ServicioImageUpload:
    def validar(
        self,
        nombre_imagen: str,
        tamano_mb: float,
        content_type: str | None = None,
    ) -> dict:
        if tamano_mb > config.MAX_IMAGE_SIZE_MB:
            return {
                "valido": False,
                "error": (
                    f"La imagen supera el tamaño máximo permitido de "
                    f"{config.MAX_IMAGE_SIZE_MB} MB "
                    f"(recibido: {tamano_mb:.2f} MB)"
                ),
            }
        if content_type and content_type not in TIPOS_PERMITIDOS:
            return {
                "valido": False,
                "error": (
                    f"Tipo de archivo no permitido '{content_type}'. "
                    f"Formatos válidos: {', '.join(sorted(TIPOS_PERMITIDOS))}"
                ),
            }
        return {
            "valido": True,
            "nombre": nombre_imagen,
            "tamano_mb": round(tamano_mb, 3),
            "estado": "PENDIENTE",
        }
