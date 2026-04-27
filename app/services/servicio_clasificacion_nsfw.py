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

import httpx
import app.config as config

_CLOUDMERSIVE_URL = "https://api.cloudmersive.com/image/classify/nsfw"
_TIMEOUT_SECONDS = 15.0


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
            return {"disponible": False, "error": "CLOUDMERSIVE_API_KEY no configurada"}

        try:
            async with httpx.AsyncClient(timeout=_TIMEOUT_SECONDS) as client:
                response = await client.post(
                    _CLOUDMERSIVE_URL,
                    headers={"Apikey": api_key},
                    files={"imageFile": (filename, image_bytes)},
                )

            if response.status_code == 200:
                data = response.json()
                score = float(data.get("Score", 0.0))
                return {
                    "disponible": True,
                    "score": score,
                    "is_nsfw": data.get("IsNsfw", score >= config.NSFW_REJECT_THRESHOLD),
                }

            return {
                "disponible": False,
                "error": f"Cloudmersive respondió con HTTP {response.status_code}",
            }

        except (httpx.TimeoutException, httpx.NetworkError, httpx.HTTPError) as exc:
            return {"disponible": False, "error": str(exc)}
