"""
Unit Tests — GetJobsHandler, GetJobHandler, UpdateJobHandler, ChangeJobStatusHandler
Tests run without a real DB (repository mocked with AsyncMock).
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from aura_interviewer.application.features.jobs.dtos import UpdateJobRequest
from aura_interviewer.application.features.jobs.handlers import (
    ChangeJobStatusHandler,
    GetJobHandler,
    GetJobsHandler,
    UpdateJobHandler,
)
from aura_interviewer.core.entities.models import InterviewLanguage, JobPosting, JobStatus
from aura_interviewer.core.exceptions import (
    ForbiddenException,
    NotFoundException,
    ValidationException,
)

RECRUITER_ID = uuid4()
OTHER_RECRUITER_ID = uuid4()
JOB_ID = uuid4()


def _make_job(
    job_id=JOB_ID,
    recruiter_id=RECRUITER_ID,
    status=JobStatus.ACTIVE,
    **kwargs,
):
    defaults = dict(
        id=job_id,
        recruiter_id=recruiter_id,
        title="Backend Engineer",
        description="Build APIs",
        tech_stack="Python, FastAPI",
        language=InterviewLanguage.SPANISH,
        status=status,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )
    defaults.update(kwargs)
    return JobPosting(**defaults)


# ─── GetJobsHandler ────────────────────────────────────────────────────────────

class TestGetJobsHandler:
    async def test_returns_list_of_job_responses(self):
        repo = AsyncMock()
        repo.get_by_recruiter.return_value = [_make_job(), _make_job(job_id=uuid4())]
        result = await GetJobsHandler(repo).execute(RECRUITER_ID)
        assert len(result) == 2
        repo.get_by_recruiter.assert_awaited_once_with(RECRUITER_ID)

    async def test_returns_empty_list_when_no_jobs(self):
        repo = AsyncMock()
        repo.get_by_recruiter.return_value = []
        result = await GetJobsHandler(repo).execute(RECRUITER_ID)
        assert result == []


# ─── GetJobHandler ─────────────────────────────────────────────────────────────

class TestGetJobHandler:
    async def test_returns_job_for_owner(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job()
        result = await GetJobHandler(repo).execute(RECRUITER_ID, JOB_ID)
        assert result.id == JOB_ID
        repo.get_by_id.assert_awaited_once_with(JOB_ID)

    async def test_raises_not_found_when_job_missing(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = None
        with pytest.raises(NotFoundException):
            await GetJobHandler(repo).execute(RECRUITER_ID, JOB_ID)

    async def test_raises_forbidden_when_not_owner(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job(recruiter_id=OTHER_RECRUITER_ID)
        with pytest.raises(ForbiddenException):
            await GetJobHandler(repo).execute(RECRUITER_ID, JOB_ID)


# ─── UpdateJobHandler ──────────────────────────────────────────────────────────

class TestUpdateJobHandler:
    def _req(self, title="New Title", description="New desc", tech_stack="Go"):
        return UpdateJobRequest(title=title, description=description, tech_stack=tech_stack)

    async def test_updates_job_successfully(self):
        repo = AsyncMock()
        updated = _make_job(title="New Title", description="New desc", tech_stack="Go")
        repo.get_by_id.return_value = _make_job()
        repo.update.return_value = updated

        result = await UpdateJobHandler(repo).execute(RECRUITER_ID, JOB_ID, self._req())

        repo.update.assert_awaited_once()
        assert result.title == "New Title"

    async def test_raises_not_found_when_missing(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = None
        with pytest.raises(NotFoundException):
            await UpdateJobHandler(repo).execute(RECRUITER_ID, JOB_ID, self._req())

    async def test_raises_forbidden_when_not_owner(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job(recruiter_id=OTHER_RECRUITER_ID)
        with pytest.raises(ForbiddenException):
            await UpdateJobHandler(repo).execute(RECRUITER_ID, JOB_ID, self._req())

    async def test_raises_validation_when_job_closed(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job(status=JobStatus.CLOSED)
        with pytest.raises(ValidationException):
            await UpdateJobHandler(repo).execute(RECRUITER_ID, JOB_ID, self._req())

    async def test_raises_validation_for_empty_title(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job()
        with pytest.raises(ValidationException, match="título"):
            await UpdateJobHandler(repo).execute(RECRUITER_ID, JOB_ID, self._req(title="  "))

    async def test_raises_validation_for_empty_description(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job()
        with pytest.raises(ValidationException, match="descripción"):
            await UpdateJobHandler(repo).execute(RECRUITER_ID, JOB_ID, self._req(description=""))

    async def test_raises_validation_for_empty_tech_stack(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job()
        with pytest.raises(ValidationException, match="stack"):
            await UpdateJobHandler(repo).execute(RECRUITER_ID, JOB_ID, self._req(tech_stack="  "))


# ─── ChangeJobStatusHandler (US06) ────────────────────────────────────────────

class TestChangeJobStatusHandler:
    async def test_changes_active_to_closed(self):
        """AC06.2 — cambio de estado aplicado y confirmado."""
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job(status=JobStatus.ACTIVE)
        repo.update.return_value = _make_job(status=JobStatus.CLOSED)

        result = await ChangeJobStatusHandler(repo).execute(RECRUITER_ID, JOB_ID, JobStatus.CLOSED)

        repo.update.assert_awaited_once()
        updated_entity: JobPosting = repo.update.call_args.args[0]
        assert updated_entity.status == JobStatus.CLOSED
        assert result.status == JobStatus.CLOSED

    async def test_changes_closed_to_active(self):
        """AC06.2 — reactivar una vacante cerrada."""
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job(status=JobStatus.CLOSED)
        repo.update.return_value = _make_job(status=JobStatus.ACTIVE)

        result = await ChangeJobStatusHandler(repo).execute(RECRUITER_ID, JOB_ID, JobStatus.ACTIVE)

        assert result.status == JobStatus.ACTIVE

    async def test_archives_job(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job(status=JobStatus.ACTIVE)
        repo.update.return_value = _make_job(status=JobStatus.ARCHIVED)

        result = await ChangeJobStatusHandler(repo).execute(RECRUITER_ID, JOB_ID, JobStatus.ARCHIVED)

        assert result.status == JobStatus.ARCHIVED

    async def test_raises_not_found_when_missing(self):
        repo = AsyncMock()
        repo.get_by_id.return_value = None
        with pytest.raises(NotFoundException):
            await ChangeJobStatusHandler(repo).execute(RECRUITER_ID, JOB_ID, JobStatus.CLOSED)

    async def test_raises_forbidden_when_not_owner(self):
        """AC06.1 implícito — solo el dueño puede cambiar el estado."""
        repo = AsyncMock()
        repo.get_by_id.return_value = _make_job(recruiter_id=OTHER_RECRUITER_ID)
        with pytest.raises(ForbiddenException):
            await ChangeJobStatusHandler(repo).execute(RECRUITER_ID, JOB_ID, JobStatus.CLOSED)

    async def test_update_preserves_job_fields(self):
        """La entidad enviada al repo conserva todos los campos originales."""
        repo = AsyncMock()
        original = _make_job(title="My Vacancy", description="Desc", tech_stack="Rust")
        repo.get_by_id.return_value = original
        repo.update.return_value = _make_job(status=JobStatus.CLOSED)

        await ChangeJobStatusHandler(repo).execute(RECRUITER_ID, JOB_ID, JobStatus.CLOSED)

        saved: JobPosting = repo.update.call_args.args[0]
        assert saved.title == "My Vacancy"
        assert saved.description == "Desc"
        assert saved.tech_stack == "Rust"
