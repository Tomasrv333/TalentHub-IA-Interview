"""
Gemini LLM Service
01. Chat Completion. Envía el historial de conversación a Google Gemini API
    y retorna la respuesta del modelo. Usa httpx (ya instalado, sin deps nuevas).
    Formato de mensajes: convierte LlmMessage al formato de Gemini (role user/model).
"""

from __future__ import annotations

import structlog
import httpx
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from aura_interviewer.core.exceptions import ExternalServiceException
from aura_interviewer.core.interfaces.services.base import ILlmService, LlmMessage
from aura_interviewer.infrastructure.config import Settings

logger = structlog.get_logger(__name__)

_BASE_URL = "https://generativelanguage.googleapis.com/v1beta/models"


class GeminiService(ILlmService):
    """
    Implementa ILlmService usando la Gemini REST API.
    Los mensajes 'system' se pasan como systemInstruction.
    Los mensajes 'assistant' se mapean a role='model' (convención de Gemini).
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = httpx.AsyncClient(timeout=settings.gemini_timeout)

    @retry(
        retry=retry_if_exception_type(httpx.TransportError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def chat(self, messages: list[LlmMessage]) -> str:
        system_parts: list[dict] = []
        contents: list[dict] = []

        for msg in messages:
            if msg.role == "system":
                system_parts.append({"text": msg.content})
            else:
                # Gemini usa "model" en lugar de "assistant"
                gemini_role = "model" if msg.role == "assistant" else "user"
                contents.append({
                    "role": gemini_role,
                    "parts": [{"text": msg.content}],
                })

        payload: dict = {"contents": contents}
        if system_parts:
            payload["systemInstruction"] = {"parts": system_parts}

        url = f"{_BASE_URL}/{self._settings.gemini_model}:generateContent"
        headers = {"X-goog-api-key": self._settings.gemini_api_key}

        logger.info("gemini.chat.start", model=self._settings.gemini_model, turns=len(contents))

        try:
            response = await self._client.post(url, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
            text: str = data["candidates"][0]["content"]["parts"][0]["text"]
            logger.info("gemini.chat.done", chars=len(text))
            return text
        except httpx.TimeoutException:
            logger.warning("gemini.chat.timeout", timeout=self._settings.gemini_timeout)
            raise ExternalServiceException("Gemini", "La solicitud al LLM expiró.")
        except httpx.HTTPStatusError as exc:
            logger.error("gemini.chat.http_error", status=exc.response.status_code, body=exc.response.text[:200])
            raise ExternalServiceException("Gemini", str(exc))
        except (KeyError, IndexError) as exc:
            logger.error("gemini.chat.parse_error", error=str(exc))
            raise ExternalServiceException("Gemini", f"Respuesta inesperada del API: {exc}")

    async def aclose(self) -> None:
        await self._client.aclose()
