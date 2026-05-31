"""
Unit Tests — InitSessionHandler (US12 + US13 + US14)
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from aura_interviewer.application.features.interview.dtos import InitSessionRequest
from aura_interviewer.application.features.interview.handlers import InitSessionHandler, _parse_llm_response
from aura_interviewer.core.entities.models import Candidate, InterviewSession, SessionStatus
from aura_interviewer.core.exceptions import ExternalServiceException, NotFoundException, ValidationException

CANDIDATE_ID = uuid4()
SESSION_ID = uuid4()

VALID_LLM_RESPONSE = """{
  "opening": "Hola, gracias por participar en esta entrevista.",
  "questions": [
    {"index": 1, "question": "Cuéntame sobre tu experiencia con FastAPI."},
    {"index": 2, "question": "¿Cómo manejas la autenticación JWT en Python?"},
    {"index": 3, "question": "Describe un desafío que resolviste con PostgreSQL."}
  ]
}"""


def _make_candidate(cv_text="Experiencia en Python y FastAPI..."):
    return Candidate(
        id=CANDIDATE_ID,
        job_posting_id=uuid4(),
        full_name="Juan Pérez",
        email="juan@example.com",
        cv_url="https://storage/cv.pdf",
        cv_text=cv_text,
        applied_at=MagicMock(),
    )


def _make_session():
    return InterviewSession(
        id=SESSION_ID,
        candidate_id=CANDIDATE_ID,
        status=SessionStatus.ACTIVE,
        turn_count=0,
        max_turns=5,
        started_at=MagicMock(),
    )


def _make_handler(candidate_repo=None, interview_repo=None, llm=None):
    candidate_repo = candidate_repo or AsyncMock()
    interview_repo = interview_repo or AsyncMock()
    llm = llm or AsyncMock()
    return InitSessionHandler(
        candidate_repo=candidate_repo,
        interview_repo=interview_repo,
        llm_service=llm,
    ), candidate_repo, interview_repo, llm


class TestInitSessionHandler:
    async def test_returns_session_id_and_questions(self):
        """US14 + US13 — crea sesión y retorna 3 preguntas."""
        handler, candidate_repo, interview_repo, llm = _make_handler()
        candidate_repo.get_by_id.return_value = _make_candidate()
        interview_repo.create_session.return_value = _make_session()
        interview_repo.add_message.return_value = MagicMock()
        llm.chat.return_value = VALID_LLM_RESPONSE

        result = await handler.execute(InitSessionRequest(candidate_id=CANDIDATE_ID))

        assert result.session_id == SESSION_ID
        assert len(result.questions) == 3
        assert result.opening_message != ""
        interview_repo.create_session.assert_awaited_once()
        interview_repo.add_message.assert_awaited_once()

    async def test_missing_candidate_raises_not_found(self):
        handler, candidate_repo, _, _ = _make_handler()
        candidate_repo.get_by_id.return_value = None

        with pytest.raises(NotFoundException):
            await handler.execute(InitSessionRequest(candidate_id=CANDIDATE_ID))

    async def test_empty_cv_raises_validation_error(self):
        handler, candidate_repo, _, _ = _make_handler()
        candidate_repo.get_by_id.return_value = _make_candidate(cv_text="  ")

        with pytest.raises(ValidationException, match="CV"):
            await handler.execute(InitSessionRequest(candidate_id=CANDIDATE_ID))

    async def test_llm_failure_marks_session_abandoned(self):
        """US28 — si el LLM falla la sesión queda como abandoned."""
        handler, candidate_repo, interview_repo, llm = _make_handler()
        candidate_repo.get_by_id.return_value = _make_candidate()
        interview_repo.create_session.return_value = _make_session()
        llm.chat.side_effect = ExternalServiceException("Ollama", "timeout")

        with pytest.raises(ExternalServiceException):
            await handler.execute(InitSessionRequest(candidate_id=CANDIDATE_ID))

        updated: InterviewSession = interview_repo.update_session.call_args.args[0]
        assert updated.status == SessionStatus.ABANDONED

    async def test_llm_response_wrapped_in_markdown_is_parsed(self):
        """AC13.2 — parsea correctamente cuando el LLM envuelve JSON en ```json."""
        wrapped = f"```json\n{VALID_LLM_RESPONSE}\n```"
        result = _parse_llm_response(wrapped)
        assert len(result["questions"]) == 3

    async def test_invalid_json_raises_validation_error(self):
        with pytest.raises(ValidationException):
            _parse_llm_response("Esto no es JSON")

    async def test_wrong_question_count_raises_validation_error(self):
        """AC13.1 — debe haber exactamente 3 preguntas."""
        bad = '{"opening": "Hola", "questions": [{"index": 1, "question": "Solo una"}]}'
        with pytest.raises(ValidationException, match="3"):
            _parse_llm_response(bad)

    async def test_missing_opening_raises_validation_error(self):
        bad = '{"questions": [{"index": 1, "question": "Q1"}, {"index": 2, "question": "Q2"}, {"index": 3, "question": "Q3"}]}'
        with pytest.raises(ValidationException, match="campos"):
            _parse_llm_response(bad)

    async def test_question_without_index_raises_validation_error(self):
        bad = '{"opening": "Hola", "questions": [{"question": "Q1"}, {"question": "Q2"}, {"question": "Q3"}]}'
        with pytest.raises(ValidationException, match="Formato"):
            _parse_llm_response(bad)

    async def test_plain_json_without_markdown_is_parsed(self):
        result = _parse_llm_response(VALID_LLM_RESPONSE)
        assert result["opening"] == "Hola, gracias por participar en esta entrevista."
        assert len(result["questions"]) == 3

    async def test_questions_not_list_raises_validation_error(self):
        bad = '{"opening": "Hola", "questions": "no es lista"}'
        with pytest.raises(ValidationException):
            _parse_llm_response(bad)

    async def test_llm_sends_correct_prompt_referencing_cv(self):
        """AC13.1 — el prompt al LLM incluye el texto del CV."""
        handler, candidate_repo, interview_repo, llm = _make_handler()
        candidate_repo.get_by_id.return_value = _make_candidate(cv_text="Experto en Rust y WebAssembly")
        interview_repo.create_session.return_value = _make_session()
        interview_repo.add_message.return_value = MagicMock()
        llm.chat.return_value = VALID_LLM_RESPONSE

        await handler.execute(InitSessionRequest(candidate_id=CANDIDATE_ID))

        call_messages = llm.chat.call_args.args[0]
        user_content = next(m.content for m in call_messages if m.role == "user")
        assert "Rust y WebAssembly" in user_content
