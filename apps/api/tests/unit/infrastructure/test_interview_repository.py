"""Unit Tests — SupabaseInterviewRepository mappers (US14)."""

from __future__ import annotations

from uuid import uuid4

from aura_interviewer.core.entities.models import MessageRole, SessionStatus
from aura_interviewer.infrastructure.persistence.repositories.supabase_interview_repository import (
    SupabaseInterviewRepository,
)

SESSION_ID = uuid4()
CANDIDATE_ID = uuid4()
MESSAGE_ID = uuid4()


def _session_row(**kwargs):
    defaults = {
        "id": str(SESSION_ID),
        "candidate_id": str(CANDIDATE_ID),
        "status": "active",
        "turn_count": 2,
        "max_turns": 5,
        "started_at": "2026-05-31T00:00:00+00:00",
        "completed_at": None,
    }
    defaults.update(kwargs)
    return defaults


def _message_row(**kwargs):
    defaults = {
        "id": str(MESSAGE_ID),
        "session_id": str(SESSION_ID),
        "role": "assistant",
        "content": "¿Cuéntame sobre tu experiencia con FastAPI?",
        "turn_number": 1,
        "created_at": "2026-05-31T00:01:00+00:00",
    }
    defaults.update(kwargs)
    return defaults


class TestRepositoryConstructors:
    def test_interview_repository_stores_client(self):
        from unittest.mock import MagicMock
        from aura_interviewer.infrastructure.persistence.repositories.supabase_candidate_repository import SupabaseCandidateRepository
        client = MagicMock()
        repo = SupabaseInterviewRepository(client)
        assert repo._client is client
        repo2 = SupabaseCandidateRepository(client)
        assert repo2._client is client
        from aura_interviewer.infrastructure.persistence.repositories.supabase_recruiter_repository import SupabaseRecruiterRepository
        repo3 = SupabaseRecruiterRepository(client)
        assert repo3._client is client


class TestInterviewRepositoryMappers:
    def test_row_to_session_maps_all_fields(self):
        session = SupabaseInterviewRepository._row_to_session(_session_row())
        assert session.id == SESSION_ID
        assert session.candidate_id == CANDIDATE_ID
        assert session.status == SessionStatus.ACTIVE
        assert session.turn_count == 2
        assert session.max_turns == 5
        assert session.completed_at is None

    def test_row_to_session_with_completed_at(self):
        row = _session_row(completed_at="2026-05-31T01:00:00+00:00", status="completed")
        session = SupabaseInterviewRepository._row_to_session(row)
        assert session.status == SessionStatus.COMPLETED
        assert session.completed_at is not None

    def test_row_to_message_maps_all_fields(self):
        message = SupabaseInterviewRepository._row_to_message(_message_row())
        assert message.id == MESSAGE_ID
        assert message.session_id == SESSION_ID
        assert message.role == MessageRole.ASSISTANT
        assert message.content == "¿Cuéntame sobre tu experiencia con FastAPI?"
        assert message.turn_number == 1

    def test_row_to_message_system_role(self):
        row = _message_row(role="system", content="Prompt del sistema")
        message = SupabaseInterviewRepository._row_to_message(row)
        assert message.role == MessageRole.SYSTEM

    def test_row_to_message_user_role(self):
        row = _message_row(role="user", content="Respuesta del candidato")
        message = SupabaseInterviewRepository._row_to_message(row)
        assert message.role == MessageRole.USER
