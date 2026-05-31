"""
Integration Tests — GET /api/v1/jobs/{id}/public (US07)
Endpoint público: no requiere autenticación.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from aura_interviewer.api.app import create_app
from aura_interviewer.api.dependencies import get_job_repository, get_recruiter_repository
from aura_interviewer.core.entities.models import InterviewLanguage, JobPosting, JobStatus, Recruiter

RECRUITER_ID = uuid4()
JOB_ID = uuid4()


def _mock_job(status=JobStatus.ACTIVE):
    return JobPosting(
        id=JOB_ID,
        recruiter_id=RECRUITER_ID,
        title="Backend Engineer",
        description="Build APIs with Python.",
        tech_stack="Python, FastAPI",
        language=InterviewLanguage.SPANISH,
        status=status,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )


def _mock_recruiter():
    return Recruiter(
        id=RECRUITER_ID,
        email="",
        company_name="Tech Corp",
        logo_url="https://example.com/logo.png",
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )


@pytest.fixture
def client():
    app = create_app()
    mock_job_repo = AsyncMock()
    mock_recruiter_repo = AsyncMock()
    mock_job_repo.get_by_id.return_value = _mock_job()
    mock_recruiter_repo.get_by_id.return_value = _mock_recruiter()

    app.dependency_overrides[get_job_repository] = lambda: mock_job_repo
    app.dependency_overrides[get_recruiter_repository] = lambda: mock_recruiter_repo

    with TestClient(app) as c:
        yield c, mock_job_repo

    app.dependency_overrides.clear()


def test_get_public_job_no_auth_returns_200(client):
    """AC07.1 — acceso público sin token retorna 200 con datos del job."""
    c, _ = client
    response = c.get(f"/api/v1/jobs/{JOB_ID}/public")
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["title"] == "Backend Engineer"
    assert body["data"]["company_name"] == "Tech Corp"
    assert body["errors"] is None


def test_get_public_job_returns_expected_fields(client):
    """AC07.2 — la respuesta incluye todos los campos necesarios para el portal."""
    c, _ = client
    response = c.get(f"/api/v1/jobs/{JOB_ID}/public")
    data = response.json()["data"]
    assert "title" in data
    assert "description" in data
    assert "tech_stack" in data
    assert "company_name" in data
    assert "language" in data


def test_get_closed_job_returns_403():
    """AC06.1 — vacante cerrada devuelve 403 en el endpoint público."""
    app = create_app()
    mock_job_repo = AsyncMock()
    mock_recruiter_repo = AsyncMock()
    mock_job_repo.get_by_id.return_value = _mock_job(status=JobStatus.CLOSED)

    app.dependency_overrides[get_job_repository] = lambda: mock_job_repo
    app.dependency_overrides[get_recruiter_repository] = lambda: mock_recruiter_repo

    with TestClient(app) as c:
        response = c.get(f"/api/v1/jobs/{JOB_ID}/public")

    app.dependency_overrides.clear()
    assert response.status_code == 403


def test_get_nonexistent_job_returns_404():
    app = create_app()
    mock_job_repo = AsyncMock()
    mock_recruiter_repo = AsyncMock()
    mock_job_repo.get_by_id.return_value = None

    app.dependency_overrides[get_job_repository] = lambda: mock_job_repo
    app.dependency_overrides[get_recruiter_repository] = lambda: mock_recruiter_repo

    with TestClient(app) as c:
        response = c.get(f"/api/v1/jobs/{JOB_ID}/public")

    app.dependency_overrides.clear()
    assert response.status_code == 404
