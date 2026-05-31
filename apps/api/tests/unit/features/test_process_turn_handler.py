"""
Unit Tests — ProcessTurnHandler (US17 + US18 + US19 + US23)
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from aura_interviewer.application.features.interview.handlers import ProcessTurnHandler
from aura_interviewer.core.entities.models import InterviewSession, SessionStatus
from aura_interviewer.core.exceptions import NotFoundException, ValidationException

SESSION_ID = uuid4()
CANDIDATE_ID = uuid4()


def _make_session(turn_count=0, max_turns=5, status=SessionStatus.ACTIVE):
    return InterviewSession(
        id=SESSION_ID,
        candidate_id=CANDIDATE_ID,
        status=status,
        turn_count=turn_count,
        max_turns=max_turns,
        started_at=MagicMock(),
    )


def _make_handler(repo=None, llm=None, stt=None):
    repo = repo or AsyncMock()
    llm = llm or AsyncMock()
    stt = stt or AsyncMock()
    return ProcessTurnHandler(interview_repo=repo, llm_service=llm, transcription_service=stt), repo, llm, stt


class TestProcessTurnHandler:
    async def test_normal_turn_returns_llm_reply(self):
        """US19 — turno normal retorna respuesta del LLM."""
        handler, repo, llm, stt = _make_handler()
        repo.get_session_by_id.return_value = _make_session(turn_count=0)
        repo.get_messages_by_session.return_value = []
        repo.add_message.return_value = MagicMock()
        repo.update_session.return_value = MagicMock()
        stt.transcribe.return_value = "Mi experiencia con Python es de 5 años."
        llm.chat.return_value = "Interesante. ¿Puedes contarme sobre un proyecto específico?"

        result = await handler.execute(SESSION_ID, b"audio", "es")

        assert result.transcription == "Mi experiencia con Python es de 5 años."
        assert result.assistant_reply == "Interesante. ¿Puedes contarme sobre un proyecto específico?"
        assert result.is_finished is False
        assert result.turn_number == 1

    async def test_last_turn_completes_session(self):
        """US23 — último turno cierra la sesión con mensaje de despedida."""
        handler, repo, llm, stt = _make_handler()
        repo.get_session_by_id.return_value = _make_session(turn_count=4, max_turns=5)
        repo.add_message.return_value = MagicMock()
        repo.update_session.return_value = MagicMock()
        stt.transcribe.return_value = "Mi respuesta final."

        result = await handler.execute(SESSION_ID, b"audio", "es")

        assert result.is_finished is True
        assert result.finish_message is not None
        assert "Muchas gracias" in result.finish_message
        # Verifica que la sesión se marcó como completed — AC23.1
        updated_session = repo.update_session.call_args.args[0]
        assert updated_session.status == SessionStatus.COMPLETED
        assert updated_session.completed_at is not None

    async def test_missing_session_raises_not_found(self):
        handler, repo, _, _ = _make_handler()
        repo.get_session_by_id.return_value = None

        with pytest.raises(NotFoundException):
            await handler.execute(SESSION_ID, b"audio", "es")

    async def test_completed_session_raises_validation(self):
        handler, repo, _, _ = _make_handler()
        repo.get_session_by_id.return_value = _make_session(status=SessionStatus.COMPLETED)

        with pytest.raises(ValidationException, match="activa"):
            await handler.execute(SESSION_ID, b"audio", "es")

    async def test_empty_audio_propagates_validation_error(self):
        """AC17.2 — audio vacío/sin voz lanza ValidationException desde STT."""
        handler, repo, _, stt = _make_handler()
        repo.get_session_by_id.return_value = _make_session()
        stt.transcribe.side_effect = ValidationException("No se detectó audio.")

        with pytest.raises(ValidationException, match="audio"):
            await handler.execute(SESSION_ID, b"silence", "es")

    async def test_llm_failure_marks_session_abandoned(self):
        """US28 AC28.1 — fallo definitivo del LLM abandona la sesión."""
        from aura_interviewer.core.exceptions import ExternalServiceException
        handler, repo, llm, stt = _make_handler()
        repo.get_session_by_id.return_value = _make_session()
        repo.add_message.return_value = MagicMock()
        repo.update_session.return_value = MagicMock()
        stt.transcribe.return_value = "Mi respuesta"
        llm.chat.side_effect = ExternalServiceException("Gemini", "timeout tras 3 reintentos")

        with pytest.raises(ExternalServiceException):
            await handler.execute(SESSION_ID, b"audio", "es")

        # AC28.1 — sesión marcada como abandoned
        updated: InterviewSession = repo.update_session.call_args.args[0]
        assert updated.status == SessionStatus.ABANDONED

    async def test_user_message_persisted_before_llm(self):
        """AC18.2 — mensaje del candidato se persiste antes de llamar al LLM."""
        handler, repo, llm, stt = _make_handler()
        repo.get_session_by_id.return_value = _make_session()
        repo.get_messages_by_session.return_value = []
        repo.add_message.return_value = MagicMock()
        repo.update_session.return_value = MagicMock()
        stt.transcribe.return_value = "Mi respuesta"
        llm.chat.return_value = "Siguiente pregunta"

        call_order = []
        repo.add_message.side_effect = lambda m: call_order.append(m.role.value) or MagicMock()
        llm.chat.side_effect = lambda msgs: call_order.append("llm") or "Respuesta"

        await handler.execute(SESSION_ID, b"audio", "es")

        assert call_order[0] == "user"
        assert "llm" in call_order
        assert call_order.index("user") < call_order.index("llm")
