"""Unit Tests — GeminiService con respx para mockear httpx."""

from __future__ import annotations

import json
import pytest
import respx
import httpx

from aura_interviewer.core.exceptions import ExternalServiceException
from aura_interviewer.core.interfaces.services.base import LlmMessage
from aura_interviewer.infrastructure.external_services.gemini.gemini_service import GeminiService
from aura_interviewer.infrastructure.config import Settings


def _make_settings(**kwargs) -> Settings:
    defaults = dict(
        supabase_url="https://x.supabase.co",
        supabase_service_role_key="key",
        supabase_anon_key="anon",
        gemini_api_key="test-key",
        gemini_model="gemini-2.0-flash",
        gemini_timeout=10,
    )
    defaults.update(kwargs)
    return Settings(**defaults)


def _gemini_response(text: str) -> dict:
    return {"candidates": [{"content": {"parts": [{"text": text}]}}]}


class TestGeminiService:
    @respx.mock
    async def test_returns_text_from_api(self):
        respx.post(url__startswith="https://generativelanguage.googleapis.com").mock(
            return_value=httpx.Response(200, json=_gemini_response("Respuesta del modelo"))
        )
        service = GeminiService(_make_settings())
        result = await service.chat([LlmMessage(role="user", content="Hola")])
        assert result == "Respuesta del modelo"

    @respx.mock
    async def test_system_message_sent_as_system_instruction(self):
        captured = {}
        def capture(request, route):
            captured["body"] = json.loads(request.content)
            return httpx.Response(200, json=_gemini_response("ok"))

        respx.post(url__startswith="https://generativelanguage.googleapis.com").mock(side_effect=capture)
        service = GeminiService(_make_settings())
        await service.chat([
            LlmMessage(role="system", content="Eres un entrevistador"),
            LlmMessage(role="user", content="Hola"),
        ])
        assert "systemInstruction" in captured["body"]
        assert captured["body"]["systemInstruction"]["parts"][0]["text"] == "Eres un entrevistador"

    @respx.mock
    async def test_assistant_role_mapped_to_model(self):
        captured = {}
        def capture(request, route):
            captured["body"] = json.loads(request.content)
            return httpx.Response(200, json=_gemini_response("ok"))

        respx.post(url__startswith="https://generativelanguage.googleapis.com").mock(side_effect=capture)
        service = GeminiService(_make_settings())
        await service.chat([LlmMessage(role="assistant", content="Respuesta previa")])
        assert captured["body"]["contents"][0]["role"] == "model"

    @respx.mock
    async def test_http_error_raises_external_service_exception(self):
        respx.post(url__startswith="https://generativelanguage.googleapis.com").mock(
            return_value=httpx.Response(429, json={"error": {"message": "quota exceeded"}})
        )
        service = GeminiService(_make_settings())
        with pytest.raises(ExternalServiceException, match="Gemini"):
            await service.chat([LlmMessage(role="user", content="test")])

    @respx.mock
    async def test_timeout_raises_external_service_exception(self):
        respx.post(url__startswith="https://generativelanguage.googleapis.com").mock(side_effect=httpx.TimeoutException("timeout"))
        service = GeminiService(_make_settings())
        with pytest.raises(ExternalServiceException, match="expiró"):
            await service.chat([LlmMessage(role="user", content="test")])

    async def test_aclose_runs_without_error(self):
        service = GeminiService(_make_settings())
        await service.aclose()
