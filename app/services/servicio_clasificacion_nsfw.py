"""
ServicioClasificacionNSFW — SOA Service + Patrón Fachada (Entrega 1 y 2)

Encapsula toda la comunicación con la API de Cloudmersive.
Ningún otro módulo llama directamente a Cloudmersive — toda interacción pasa por aquí.

Requerimientos cubiertos:
  FR-04  — Ejecutar clasificación NSFW y guardar el score.
  NFR-02 — API Key solo en backend, nunca expuesta al cliente.
  NFR-06 — Si Cloudmersive falla → disponible=False (la fachada asigna EN_REVISION).

NSFW consume 20 API calls por imagen (plan gratuito = 600 calls/mes ≈ 30 imágenes).
"""

import logging

import httpx
import app.config as config

logger = logging.getLogger(__name__)

_CLOUDMERSIVE_URL = "https://api.cloudmersive.com/image/nsfw/classify"
_TIMEOUT_SECONDS = 120.0


class ServicioClasificacionNSFW:
    async def clasificar(self, image_bytes: bytes, filename: str) -> dict:
        """
        Envía la imagen a Cloudmersive y retorna el score NSFW.

        Retorno exitoso:
          {"disponible": True, "score": 0.05, "is_nsfw": False}

        Retorno en fallo (timeout, red, key inválida):
          {"disponible": False, "error": "..."}
        """
        api_key = config.CLOUDMERSIVE_API_KEY
        if not api_key:
            logger.error("Clasificación NSFW abortada: CLOUDMERSIVE_API_KEY no configurada")
            return {"disponible": False, "error": "CLOUDMERSIVE_API_KEY no configurada"}

        logger.info("Enviando imagen '%s' (%d bytes) a Cloudmersive", filename, len(image_bytes))
        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT_SECONDS) as client:
                response = await client.post(
                    _CLOUDMERSIVE_URL,
                    headers={"Apikey": api_key},
                    files={"imageFile": (filename, image_bytes)},
                )

            logger.info(
                "Cloudmersive respondió HTTP %s para '%s'", response.status_code, filename
            )

            if response.status_code == 200:
                data = response.json()
                score = float(data.get("Score", 0.0))
                logger.info(
                    "Clasificación exitosa — archivo='%s' score=%.4f is_nsfw=%s",
                    filename,
                    score,
                    data.get("IsNsfw", score >= config.NSFW_REJECT_THRESHOLD),
                )
                return {
                    "disponible": True,
                    "score": score,
                    "is_nsfw": data.get("IsNsfw", score >= config.NSFW_REJECT_THRESHOLD),
                }

            logger.error(
                "Cloudmersive devolvió error HTTP %s para '%s' — body: %s",
                response.status_code,
                filename,
                response.text[:500],
            )
            return {
                "disponible": False,
                "error": f"Cloudmersive respondió con HTTP {response.status_code}",
            }

        except httpx.TimeoutException as exc:
            logger.error("Timeout al contactar Cloudmersive para '%s': %s", filename, exc)
            return {"disponible": False, "error": str(exc)}
        except httpx.NetworkError as exc:
            logger.error("Error de red al contactar Cloudmersive para '%s': %s", filename, exc)
            return {"disponible": False, "error": str(exc)}
        except httpx.HTTPError as exc:
            logger.error("Error HTTP inesperado en Cloudmersive para '%s': %s", filename, exc)
            return {"disponible": False, "error": str(exc)}
