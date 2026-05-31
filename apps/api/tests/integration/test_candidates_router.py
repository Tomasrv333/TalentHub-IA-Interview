"""
Integration Tests — POST /api/v1/candidates/cv y POST /api/v1/candidates (US09 + US10)
"""

from __future__ import annotations

import io
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from aura_interviewer.api.app import create_app
from aura_interviewer.api.dependencies import (
    get_candidate_repository,
    get_job_repository,
    get_pdf_extractor,
    get_storage_service,
)
from aura_interviewer.core.entities.models import Candidate, InterviewLanguage, JobPosting, JobStatus

JOB_ID = uuid4()
CANDIDATE_ID = uuid4()


def _mock_job(status=JobStatus.ACTIVE):
    return JobPosting(
        id=JOB_ID,
        recruiter_id=uuid4(),
        title="Backend Engineer",
        description="Build APIs",
        tech_stack="Python",
        language=InterviewLanguage.SPANISH,
        status=status,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )


def _mock_candidate():
    return Candidate(
        id=CANDIDATE_ID,
        job_posting_id=JOB_ID,
        full_name="Juan Pérez",
        email="juan@example.com",
        cv_url="https://storage/cv.pdf",
        cv_text="Experiencia en Python",
        applied_at=MagicMock(),
    )


@pytest.fixture
def cv_client():
    app = create_app()
    mock_job_repo = AsyncMock()
    mock_pdf_service = MagicMock()
    mock_storage = AsyncMock()

    mock_job_repo.get_by_id.return_value = _mock_job()
    mock_pdf_service.extract_text.return_value = "Experiencia en Python"
    mock_storage.upload.return_value = "https://storage/cvs/test.pdf"

    app.dependency_overrides[get_job_repository] = lambda: mock_job_repo
    app.dependency_overrides[get_pdf_extractor] = lambda: mock_pdf_service
    app.dependency_overrides[get_storage_service] = lambda: mock_storage

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


@pytest.fixture
def candidate_client():
    app = create_app()
    mock_repo = AsyncMock()
    mock_repo.exists_by_email_and_job.return_value = False
    mock_repo.create.return_value = _mock_candidate()

    app.dependency_overrides[get_candidate_repository] = lambda: mock_repo

    with TestClient(app) as c:
        yield c, mock_repo

    app.dependency_overrides.clear()


def test_upload_cv_returns_200_with_text(cv_client):
    """AC09.1 — extracción exitosa retorna cv_url y cv_text."""
    pdf_bytes = b"%PDF-1.4 fake content"
    response = cv_client.post(
        "/api/v1/candidates/cv",
        data={"job_id": str(JOB_ID)},
        files={"file": ("cv.pdf", pdf_bytes, "application/pdf")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["cv_url"] == "https://storage/cvs/test.pdf"
    assert body["data"]["cv_text"] == "Experiencia en Python"


def test_upload_cv_non_pdf_returns_400(cv_client):
    """AC08.1 — archivos que no son PDF son rechazados en el backend también."""
    response = cv_client.post(
        "/api/v1/candidates/cv",
        data={"job_id": str(JOB_ID)},
        files={"file": ("cv.docx", b"Word content", "application/msword")},
    )
    assert response.status_code == 400


def test_create_candidate_returns_201(candidate_client):
    """AC10.1 — primer candidato creado exitosamente."""
    c, _ = candidate_client
    response = c.post(
        "/api/v1/candidates",
        json={
            "job_posting_id": str(JOB_ID),
            "full_name": "Juan Pérez",
            "email": "juan@example.com",
            "cv_url": "https://storage/cv.pdf",
            "cv_text": "Experiencia en Python",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["data"]["full_name"] == "Juan Pérez"
    assert body["errors"] is None


def test_upload_cv_over_5mb_returns_400(cv_client):
    """AC08.2 — archivos mayores de 5MB son rechazados."""
    big_content = b"a" * (5 * 1024 * 1024 + 1)
    response = cv_client.post(
        "/api/v1/candidates/cv",
        data={"job_id": str(JOB_ID)},
        files={"file": ("big.pdf", big_content, "application/pdf")},
    )
    assert response.status_code == 400


def test_create_candidate_duplicate_email_returns_409(candidate_client):
    """AC10.1 — email duplicado en la misma vacante retorna 409."""
    c, repo = candidate_client
    repo.exists_by_email_and_job.return_value = True

    response = c.post(
        "/api/v1/candidates",
        json={
            "job_posting_id": str(JOB_ID),
            "full_name": "Juan Pérez",
            "email": "juan@example.com",
        },
    )
    assert response.status_code == 409
