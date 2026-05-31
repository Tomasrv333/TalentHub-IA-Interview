"""Unit Tests — GenerateReportHandler, GetTranscriptHandler, ListCandidatesWithScoreHandler."""

from __future__ import annotations

from datetime import datetime, timezone
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from aura_interviewer.application.features.candidates.dtos import CandidateWithScoreResponse
from aura_interviewer.application.features.candidates.handlers import ListCandidatesWithScoreHandler
from aura_interviewer.application.features.interview.dtos import GenerateReportRequest
from aura_interviewer.application.features.interview.handlers import (
    GenerateReportHandler,
    GetTranscriptHandler,
    _parse_report_response,
)
from aura_interviewer.core.entities.models import (
    Candidate, EvaluationReport, InterviewMessage, InterviewSession,
    MessageRole, SessionStatus,
)
from aura_interviewer.core.exceptions import NotFoundException, ValidationException

SESSION_ID = uuid4()
CANDIDATE_ID = uuid4()
JOB_ID = uuid4()

VALID_REPORT_JSON = '{"score": 78, "pros": "Sólidos conocimientos de Python; Buena comunicación", "cons": "Poca experiencia en cloud", "verdict": "Recomendado"}'


def _make_session(status=SessionStatus.COMPLETED):
    return InterviewSession(
        id=SESSION_ID, candidate_id=CANDIDATE_ID, status=status,
        turn_count=5, max_turns=5, started_at=MagicMock(),
    )


_NOW = datetime(2026, 5, 31, 12, 0, 0, tzinfo=timezone.utc)


def _make_message(role=MessageRole.USER, content="Respuesta del candidato", turn=1):
    return InterviewMessage(
        id=uuid4(), session_id=SESSION_ID, role=role,
        content=content, turn_number=turn, created_at=_NOW,
    )


def _make_candidate(score=None):
    return Candidate(
        id=CANDIDATE_ID, job_posting_id=JOB_ID, full_name="Juan",
        email="juan@test.com", cv_url=None, cv_text=None, applied_at=MagicMock(),
    )


# ─── GenerateReportHandler ────────────────────────────────────────────────────

class TestGenerateReportHandler:
    def _make_handler(self, repo=None, llm=None):
        repo = repo or AsyncMock()
        llm = llm or AsyncMock()
        return GenerateReportHandler(interview_repo=repo, llm_service=llm), repo, llm

    async def test_generates_report_successfully(self):
        handler, repo, llm = self._make_handler()
        repo.get_session_by_id.return_value = _make_session()
        repo.get_report_by_session.return_value = None  # no existe aún
        repo.get_messages_by_session.return_value = [
            _make_message(MessageRole.ASSISTANT, "¿Cuéntame sobre Python?"),
            _make_message(MessageRole.USER, "Tengo 5 años de experiencia"),
        ]
        saved_report = EvaluationReport(
            id=uuid4(), session_id=SESSION_ID, score=78,
            pros="Sólidos conocimientos", cons="Poca experiencia en cloud",
            verdict="Recomendado", raw_json=VALID_REPORT_JSON, generated_at=_NOW,
        )
        repo.save_report.return_value = saved_report
        llm.chat.return_value = VALID_REPORT_JSON

        result = await handler.execute(GenerateReportRequest(session_id=SESSION_ID))

        assert result.score == 78
        assert result.verdict == "Recomendado"
        repo.save_report.assert_awaited_once()

    async def test_returns_existing_report_without_calling_llm(self):
        """Idempotencia — si ya existe el reporte no llama al LLM."""
        handler, repo, llm = self._make_handler()
        repo.get_session_by_id.return_value = _make_session()
        existing = EvaluationReport(
            id=uuid4(), session_id=SESSION_ID, score=90,
            pros="Excelente", cons="Ninguna", verdict="Muy recomendado",
            raw_json=VALID_REPORT_JSON, generated_at=_NOW,
        )
        repo.get_report_by_session.return_value = existing

        result = await handler.execute(GenerateReportRequest(session_id=SESSION_ID))

        assert result.score == 90
        llm.chat.assert_not_awaited()
        repo.save_report.assert_not_awaited()

    async def test_missing_session_raises_not_found(self):
        handler, repo, _ = self._make_handler()
        repo.get_session_by_id.return_value = None
        with pytest.raises(NotFoundException):
            await handler.execute(GenerateReportRequest(session_id=SESSION_ID))

    async def test_non_completed_session_raises_validation(self):
        handler, repo, _ = self._make_handler()
        repo.get_session_by_id.return_value = _make_session(status=SessionStatus.ACTIVE)
        with pytest.raises(ValidationException, match="completadas"):
            await handler.execute(GenerateReportRequest(session_id=SESSION_ID))


class TestParseReportResponse:
    def test_valid_json_parses_correctly(self):
        result = _parse_report_response(VALID_REPORT_JSON)
        assert result["score"] == 78
        assert result["verdict"] == "Recomendado"

    def test_score_out_of_range_raises_validation(self):
        bad = '{"score": 150, "pros": "x", "cons": "x", "verdict": "x"}'
        with pytest.raises(ValidationException, match="score"):
            _parse_report_response(bad)

    def test_missing_field_raises_validation(self):
        bad = '{"score": 80, "pros": "x", "cons": "x"}'
        with pytest.raises(ValidationException, match="verdict"):
            _parse_report_response(bad)

    def test_invalid_json_raises_validation(self):
        with pytest.raises(ValidationException):
            _parse_report_response("not json")


# ─── GetTranscriptHandler ─────────────────────────────────────────────────────

class TestGetTranscriptHandler:
    async def test_returns_only_user_and_assistant_messages(self):
        repo = AsyncMock()
        repo.get_session_by_id.return_value = _make_session()
        repo.get_messages_by_session.return_value = [
            _make_message(MessageRole.SYSTEM, "Prompt del sistema"),
            _make_message(MessageRole.ASSISTANT, "Primera pregunta", turn=1),
            _make_message(MessageRole.USER, "Mi respuesta", turn=1),
        ]
        handler = GetTranscriptHandler(interview_repo=repo)
        result = await handler.execute(SESSION_ID)

        assert len(result) == 2
        assert all(m.role in ("user", "assistant") for m in result)

    async def test_missing_session_raises_not_found(self):
        repo = AsyncMock()
        repo.get_session_by_id.return_value = None
        with pytest.raises(NotFoundException):
            await GetTranscriptHandler(interview_repo=repo).execute(SESSION_ID)


# ─── ListCandidatesWithScoreHandler ──────────────────────────────────────────

class TestListCandidatesWithScoreHandler:
    async def test_returns_candidates_sorted_by_score_desc(self):
        candidate_repo = AsyncMock()
        interview_repo = AsyncMock()

        c1, c2 = _make_candidate(), _make_candidate()
        c2.id = uuid4()
        candidate_repo.get_by_job.return_value = [c1, c2]

        s1 = _make_session()
        s2 = InterviewSession(id=uuid4(), candidate_id=c2.id, status=SessionStatus.COMPLETED,
                               turn_count=5, max_turns=5, started_at=MagicMock())

        report1 = EvaluationReport(id=uuid4(), session_id=s1.id, score=85, pros="x", cons="x",
                                   verdict="Muy recomendado", raw_json="{}", generated_at=MagicMock())
        report2 = EvaluationReport(id=uuid4(), session_id=s2.id, score=60, pros="x", cons="x",
                                   verdict="Considerar", raw_json="{}", generated_at=MagicMock())

        interview_repo.get_sessions_by_candidate.side_effect = [[s1], [s2]]
        interview_repo.get_report_by_session.side_effect = [report1, report2]

        handler = ListCandidatesWithScoreHandler(
            candidate_repo=candidate_repo, interview_repo=interview_repo
        )
        result = await handler.execute(JOB_ID)

        assert result[0].score == 85
        assert result[1].score == 60

    async def test_candidate_without_session_has_none_score(self):
        candidate_repo = AsyncMock()
        interview_repo = AsyncMock()
        candidate_repo.get_by_job.return_value = [_make_candidate()]
        interview_repo.get_sessions_by_candidate.return_value = []

        result = await ListCandidatesWithScoreHandler(
            candidate_repo=candidate_repo, interview_repo=interview_repo
        ).execute(JOB_ID)

        assert result[0].score is None
