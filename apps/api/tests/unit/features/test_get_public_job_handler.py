"""
Unit Tests — GetPublicJobHandler (US07)
Tests run without a real DB (repositories mocked with AsyncMock).
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from aura_interviewer.application.features.jobs.handlers import GetPublicJobHandler
from aura_interviewer.core.entities.models import InterviewLanguage, JobPosting, JobStatus, Recruiter
from aura_interviewer.core.exceptions import ForbiddenException, NotFoundException

RECRUITER_ID = uuid4()
JOB_ID = uuid4()


def _make_job(status=JobStatus.ACTIVE, **kwargs):
    defaults = dict(
        id=JOB_ID,
        recruiter_id=RECRUITER_ID,
        title="Backend Engineer",
        description="Build scalable APIs with Python and FastAPI.",
        tech_stack="Python, FastAPI, PostgreSQL",
        language=InterviewLanguage.SPANISH,
        status=status,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )
    defaults.update(kwargs)
    return JobPosting(**defaults)


def _make_recruiter(**kwargs):
    defaults = dict(
        id=RECRUITER_ID,
        email="company@test.com",
        company_name="Tech Corp",
        logo_url="https://example.com/logo.png",
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )
    defaults.update(kwargs)
    return Recruiter(**defaults)


def _make_handler(job_repo=None, recruiter_repo=None):
    job_repo = job_repo or AsyncMock()
    recruiter_repo = recruiter_repo or AsyncMock()
    return GetPublicJobHandler(job_repo=job_repo, recruiter_repo=recruiter_repo), job_repo, recruiter_repo


class TestGetPublicJobHandler:
    async def test_active_job_returns_public_response(self):
        """AC07.1 — retorna datos del job activo con info de la empresa."""
        handler, job_repo, recruiter_repo = _make_handler()
        job_repo.get_by_id.return_value = _make_job()
        recruiter_repo.get_by_id.return_value = _make_recruiter()

        result = await handler.execute(JOB_ID)

        assert result.title == "Backend Engineer"
        assert result.description == "Build scalable APIs with Python and FastAPI."
        assert result.tech_stack == "Python, FastAPI, PostgreSQL"
        assert result.company_name == "Tech Corp"
        assert result.logo_url == "https://example.com/logo.png"
        job_repo.get_by_id.assert_awaited_once_with(JOB_ID)

    async def test_recruiter_without_profile_returns_empty_company_name(self):
        """Si el reclutador no tiene perfil configurado, company_name es cadena vacía."""
        handler, job_repo, recruiter_repo = _make_handler()
        job_repo.get_by_id.return_value = _make_job()
        recruiter_repo.get_by_id.return_value = None

        result = await handler.execute(JOB_ID)

        assert result.company_name == ""
        assert result.logo_url is None

    async def test_missing_job_raises_not_found(self):
        """Job inexistente lanza NotFoundException."""
        handler, job_repo, _ = _make_handler()
        job_repo.get_by_id.return_value = None

        with pytest.raises(NotFoundException):
            await handler.execute(JOB_ID)

    async def test_closed_job_raises_forbidden(self):
        """AC06.1 — vacante cerrada no es accesible públicamente."""
        handler, job_repo, _ = _make_handler()
        job_repo.get_by_id.return_value = _make_job(status=JobStatus.CLOSED)

        with pytest.raises(ForbiddenException):
            await handler.execute(JOB_ID)

    async def test_archived_job_raises_forbidden(self):
        """Vacante archivada tampoco es accesible públicamente."""
        handler, job_repo, _ = _make_handler()
        job_repo.get_by_id.return_value = _make_job(status=JobStatus.ARCHIVED)

        with pytest.raises(ForbiddenException):
            await handler.execute(JOB_ID)

    async def test_response_includes_language(self):
        """La respuesta incluye el idioma de la entrevista."""
        handler, job_repo, recruiter_repo = _make_handler()
        job_repo.get_by_id.return_value = _make_job(language=InterviewLanguage.ENGLISH)
        recruiter_repo.get_by_id.return_value = _make_recruiter()

        result = await handler.execute(JOB_ID)

        assert result.language == InterviewLanguage.ENGLISH
