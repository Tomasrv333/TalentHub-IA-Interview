"""Integration Tests — POST /api/v1/interview/sessions (US14 + US12 + US13)"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from aura_interviewer.api.app import create_app
from aura_interviewer.api.dependencies import (
    get_candidate_repository,
    get_interview_repository,
    get_ollama_service,
)
from aura_interviewer.core.entities.models import Candidate, InterviewSession, SessionStatus

CANDIDATE_ID = uuid4()
SESSION_ID = uuid4()

VALID_LLM = """{
  "opening": "Bienvenido a la entrevista.",
  "questions": [
    {"index": 1, "question": "Pregunta 1 sobre Python"},
    {"index": 2, "question": "Pregunta 2 sobre FastAPI"},
    {"index": 3, "question": "Pregunta 3 sobre bases de datos"}
  ]
}"""


@pytest.fixture
def client():
    app = create_app()

    mock_candidate_repo = AsyncMock()
    mock_interview_repo = AsyncMock()
    mock_llm = AsyncMock()

    mock_candidate_repo.get_by_id.return_value = Candidate(
        id=CANDIDATE_ID, job_posting_id=uuid4(), full_name="Juan",
        email="juan@example.com", cv_url="https://storage/cv.pdf",
        cv_text="Experiencia en Python y FastAPI desde 2019.",
        applied_at=MagicMock(),
    )
    mock_interview_repo.create_session.return_value = InterviewSession(
        id=SESSION_ID, candidate_id=CANDIDATE_ID, status=SessionStatus.ACTIVE,
        turn_count=0, max_turns=5, started_at=MagicMock(),
    )
    mock_interview_repo.add_message.return_value = MagicMock()
    mock_llm.chat.return_value = VALID_LLM

    app.dependency_overrides[get_candidate_repository] = lambda: mock_candidate_repo
    app.dependency_overrides[get_interview_repository] = lambda: mock_interview_repo
    app.dependency_overrides[get_ollama_service] = lambda: mock_llm

    with TestClient(app) as c:
        yield c
    app.dependency_overrides.clear()


def test_init_session_returns_201_with_questions(client):
    """AC14.1 + AC13.1 — retorna session_id y 3 preguntas."""
    response = client.post(
        "/api/v1/interview/sessions",
        json={"candidate_id": str(CANDIDATE_ID)},
    )
    assert response.status_code == 201
    body = response.json()
    assert body["data"]["session_id"] == str(SESSION_ID)
    assert len(body["data"]["questions"]) == 3
    assert body["errors"] is None


def test_init_session_llm_timeout_returns_502(client):
    """US28 — timeout de Ollama retorna 502."""
    from aura_interviewer.core.exceptions import ExternalServiceException
    app = create_app()
    mock_candidate_repo = AsyncMock()
    mock_interview_repo = AsyncMock()
    mock_llm = AsyncMock()

    mock_candidate_repo.get_by_id.return_value = Candidate(
        id=CANDIDATE_ID, job_posting_id=uuid4(), full_name="Juan",
        email="juan@example.com", cv_url=None,
        cv_text="Python developer with 5 years experience.",
        applied_at=MagicMock(),
    )
    mock_interview_repo.create_session.return_value = InterviewSession(
        id=SESSION_ID, candidate_id=CANDIDATE_ID, status=SessionStatus.ACTIVE,
        turn_count=0, max_turns=5, started_at=MagicMock(),
    )
    mock_interview_repo.update_session.return_value = MagicMock()
    mock_llm.chat.side_effect = ExternalServiceException("Ollama", "timeout")

    app.dependency_overrides[get_candidate_repository] = lambda: mock_candidate_repo
    app.dependency_overrides[get_interview_repository] = lambda: mock_interview_repo
    app.dependency_overrides[get_ollama_service] = lambda: mock_llm

    with TestClient(app) as c:
        response = c.post("/api/v1/interview/sessions", json={"candidate_id": str(CANDIDATE_ID)})
    app.dependency_overrides.clear()
    assert response.status_code == 502


def test_init_session_missing_candidate_returns_404():
    app = create_app()
    mock_repo = AsyncMock()
    mock_repo.get_by_id.return_value = None
    app.dependency_overrides[get_candidate_repository] = lambda: mock_repo
    app.dependency_overrides[get_interview_repository] = lambda: AsyncMock()
    app.dependency_overrides[get_ollama_service] = lambda: AsyncMock()

    with TestClient(app) as c:
        response = c.post("/api/v1/interview/sessions", json={"candidate_id": str(uuid4())})
    app.dependency_overrides.clear()
    assert response.status_code == 404


def test_init_session_empty_cv_returns_400():
    """Candidato sin texto en CV retorna 400."""
    app = create_app()
    mock_candidate_repo = AsyncMock()
    mock_interview_repo = AsyncMock()
    mock_candidate_repo.get_by_id.return_value = Candidate(
        id=CANDIDATE_ID, job_posting_id=uuid4(), full_name="Juan",
        email="juan@example.com", cv_url=None, cv_text="  ",
        applied_at=MagicMock(),
    )
    app.dependency_overrides[get_candidate_repository] = lambda: mock_candidate_repo
    app.dependency_overrides[get_interview_repository] = lambda: mock_interview_repo
    app.dependency_overrides[get_ollama_service] = lambda: AsyncMock()

    with TestClient(app) as c:
        response = c.post("/api/v1/interview/sessions", json={"candidate_id": str(CANDIDATE_ID)})
    app.dependency_overrides.clear()
    assert response.status_code == 400
