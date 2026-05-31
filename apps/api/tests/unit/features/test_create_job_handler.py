"""
Unit Tests — CreateJobHandler
Tests run without a real DB (repository mocked with AsyncMock).
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest

from aura_interviewer.application.features.jobs.dtos import CreateJobRequest
from aura_interviewer.application.features.jobs.handlers import CreateJobHandler
from aura_interviewer.core.entities.models import InterviewLanguage, JobPosting, JobStatus
from aura_interviewer.core.exceptions import ValidationException

RECRUITER_ID = uuid4()


def _make_handler(repo=None):
    repo = repo or AsyncMock()
    return CreateJobHandler(repo=repo), repo


def _make_job(recruiter_id=RECRUITER_ID, **kwargs):
    defaults = dict(
        id=uuid4(),
        recruiter_id=recruiter_id,
        title="Backend Engineer",
        description="Build APIs",
        tech_stack="Python, FastAPI",
        language=InterviewLanguage.SPANISH,
        status=JobStatus.ACTIVE,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )
    defaults.update(kwargs)
    return JobPosting(**defaults)


@pytest.mark.asyncio
async def test_create_job_returns_job_response():
    handler, repo = _make_handler()
    repo.create.return_value = _make_job()

    req = CreateJobRequest(title="Backend Engineer", description="Build APIs", tech_stack="Python, FastAPI")
    result = await handler.execute(RECRUITER_ID, req)

    repo.create.assert_awaited_once()
    assert result.title == "Backend Engineer"
    assert result.recruiter_id == RECRUITER_ID


@pytest.mark.asyncio
async def test_create_job_passes_correct_entity_to_repo():
    handler, repo = _make_handler()
    repo.create.return_value = _make_job()

    req = CreateJobRequest(title="ML Engineer", description="Train models", tech_stack="Python, PyTorch", language="en")
    await handler.execute(RECRUITER_ID, req)

    entity: JobPosting = repo.create.call_args.args[0]
    assert entity.recruiter_id == RECRUITER_ID
    assert entity.title == "ML Engineer"
    assert entity.tech_stack == "Python, PyTorch"
    assert entity.language == InterviewLanguage.ENGLISH


@pytest.mark.asyncio
async def test_create_job_missing_title_raises_validation_error():
    handler, repo = _make_handler()
    req = CreateJobRequest(title="  ", description="Some description", tech_stack="Python")

    with pytest.raises(ValidationException, match="título"):
        await handler.execute(RECRUITER_ID, req)

    repo.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_create_job_missing_description_raises_validation_error():
    handler, repo = _make_handler()
    req = CreateJobRequest(title="Backend Dev", description="", tech_stack="Python")

    with pytest.raises(ValidationException, match="descripción"):
        await handler.execute(RECRUITER_ID, req)

    repo.create.assert_not_awaited()


@pytest.mark.asyncio
async def test_create_job_missing_tech_stack_raises_validation_error():
    handler, repo = _make_handler()
    req = CreateJobRequest(title="Backend Dev", description="Build APIs", tech_stack="  ")

    with pytest.raises(ValidationException, match="stack"):
        await handler.execute(RECRUITER_ID, req)

    repo.create.assert_not_awaited()
