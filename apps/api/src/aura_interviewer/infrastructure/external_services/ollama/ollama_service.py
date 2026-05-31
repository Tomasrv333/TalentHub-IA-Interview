"""
LLM Service
01. Chat Completion. Sends conversation history to Ollama /api/chat.
    Retries on transient failures using tenacity (exponential backoff, max 3 attempts).
    Raises ExternalServiceException on timeout or persistent failure.
"""

from __future__ import annotations

import httpx
import structlog
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_exponential

from aura_interviewer.core.exceptions import ExternalServiceException
from aura_interviewer.core.interfaces.services.base import ILlmService, LlmMessage
from aura_interviewer.infrastructure.config import Settings

logger = structlog.get_logger(__name__)


class OllamaService(ILlmService):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._client = httpx.AsyncClient(
            base_url=settings.ollama_endpoint,
            timeout=settings.ollama_timeout,
        )

    @retry(
        retry=retry_if_exception_type(httpx.TransportError),
        stop=stop_after_attempt(3),
        wait=wait_exponential(multiplier=1, min=2, max=10),
        reraise=True,
    )
    async def chat(self, messages: list[LlmMessage]) -> str:
        payload = {
            "model": self._settings.ollama_model,
            "messages": [{"role": m.role, "content": m.content} for m in messages],
            "stream": False,
            "options": {"temperature": self._settings.ollama_temperature},
        }

        logger.info("ollama.chat.start", model=self._settings.ollama_model, turns=len(messages))

        try:
            response = await self._client.post("/api/chat", json=payload)
            response.raise_for_status()
            data = response.json()
            content: str = data["message"]["content"]
            logger.info("ollama.chat.done", chars=len(content))
            return content
        except httpx.TimeoutException:
            logger.warning("ollama.chat.timeout", timeout=self._settings.ollama_timeout)
            raise ExternalServiceException("Ollama", "La solicitud al LLM expiró. Inténtalo de nuevo.")
        except httpx.HTTPStatusError as exc:
            logger.error("ollama.chat.http_error", status=exc.response.status_code)
            raise ExternalServiceException("Ollama", str(exc))

    async def aclose(self) -> None:
        await self._client.aclose()
