"""
Unit Tests — UploadCvHandler y CreateCandidateHandler (US09 + US10)
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest

from aura_interviewer.application.features.candidates.dtos import CreateCandidateRequest
from aura_interviewer.application.features.candidates.handlers import (
    CreateCandidateHandler,
    UploadCvHandler,
)
from aura_interviewer.core.entities.models import Candidate, InterviewLanguage, JobPosting, JobStatus
from aura_interviewer.core.exceptions import ConflictException, ValidationException

JOB_ID = uuid4()
RECRUITER_ID = uuid4()
CANDIDATE_ID = uuid4()


def _make_job(status=JobStatus.ACTIVE):
    return JobPosting(
        id=JOB_ID,
        recruiter_id=RECRUITER_ID,
        title="Backend Engineer",
        description="Build APIs",
        tech_stack="Python",
        language=InterviewLanguage.SPANISH,
        status=status,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )


def _make_candidate(**kwargs):
    defaults = dict(
        id=CANDIDATE_ID,
        job_posting_id=JOB_ID,
        full_name="Juan Pérez",
        email="juan@example.com",
        cv_url="https://storage/cv.pdf",
        cv_text="Experiencia en Python...",
        applied_at=MagicMock(),
    )
    defaults.update(kwargs)
    return Candidate(**defaults)


# ─── UploadCvHandler ──────────────────────────────────────────────────────────

class TestUploadCvHandler:
    def _make_handler(self, job_repo=None, pdf_service=None, storage_service=None):
        job_repo = job_repo or AsyncMock()
        pdf_service = pdf_service or MagicMock()
        storage_service = storage_service or AsyncMock()
        return UploadCvHandler(
            job_repo=job_repo,
            pdf_service=pdf_service,
            storage_service=storage_service,
        ), job_repo, pdf_service, storage_service

    async def test_valid_pdf_returns_cv_url_and_text(self):
        handler, job_repo, pdf_service, storage_service = self._make_handler()
        job_repo.get_by_id.return_value = _make_job()
        pdf_service.extract_text.return_value = "Experiencia en Python..."
        storage_service.upload.return_value = "https://storage/cvs/test.pdf"

        result = await handler.execute(JOB_ID, b"%PDF fake bytes", "cv.pdf")

        assert result.cv_url == "https://storage/cvs/test.pdf"
        assert result.cv_text == "Experiencia en Python..."
        storage_service.upload.assert_awaited_once()

    async def test_closed_job_raises_validation_error(self):
        handler, job_repo, _, _ = self._make_handler()
        job_repo.get_by_id.return_value = _make_job(status=JobStatus.CLOSED)

        with pytest.raises(ValidationException, match="cerrada"):
            await handler.execute(JOB_ID, b"%PDF bytes", "cv.pdf")

    async def test_missing_job_raises_validation_error(self):
        handler, job_repo, _, _ = self._make_handler()
        job_repo.get_by_id.return_value = None

        with pytest.raises(ValidationException):
            await handler.execute(JOB_ID, b"%PDF bytes", "cv.pdf")

    async def test_pdf_extraction_error_propagates(self):
        handler, job_repo, pdf_service, _ = self._make_handler()
        job_repo.get_by_id.return_value = _make_job()
        pdf_service.extract_text.side_effect = ValidationException("PDF inválido.")

        with pytest.raises(ValidationException, match="PDF"):
            await handler.execute(JOB_ID, b"not a pdf", "cv.pdf")


# ─── CreateCandidateHandler ───────────────────────────────────────────────────

class TestCreateCandidateHandler:
    def _make_handler(self, repo=None):
        repo = repo or AsyncMock()
        return CreateCandidateHandler(repo=repo), repo

    async def test_creates_candidate_successfully(self):
        handler, repo = self._make_handler()
        repo.exists_by_email_and_job.return_value = False
        repo.create.return_value = _make_candidate()

        req = CreateCandidateRequest(
            job_posting_id=JOB_ID,
            full_name="Juan Pérez",
            email="juan@example.com",
            cv_url="https://storage/cv.pdf",
            cv_text="Texto del CV",
        )
        result = await handler.execute(req)

        repo.create.assert_awaited_once()
        assert result.full_name == "Juan Pérez"
        assert result.email == "juan@example.com"

    async def test_duplicate_email_same_job_raises_conflict(self):
        """AC10.1 — email único por vacante."""
        handler, repo = self._make_handler()
        repo.exists_by_email_and_job.return_value = True

        req = CreateCandidateRequest(
            job_posting_id=JOB_ID,
            full_name="Juan Pérez",
            email="juan@example.com",
            cv_url=None,
            cv_text=None,
        )
        with pytest.raises(ConflictException, match="vacante"):
            await handler.execute(req)

        repo.create.assert_not_awaited()

    async def test_empty_name_raises_validation_error(self):
        handler, repo = self._make_handler()
        repo.exists_by_email_and_job.return_value = False

        req = CreateCandidateRequest(
            job_posting_id=JOB_ID,
            full_name="  ",
            email="juan@example.com",
            cv_url=None,
            cv_text=None,
        )
        with pytest.raises(ValidationException, match="nombre"):
            await handler.execute(req)

    async def test_empty_email_raises_validation_error(self):
        handler, repo = self._make_handler()
        repo.exists_by_email_and_job.return_value = False

        req = CreateCandidateRequest(
            job_posting_id=JOB_ID,
            full_name="Juan",
            email="  ",
            cv_url=None,
            cv_text=None,
        )
        with pytest.raises(ValidationException, match="email"):
            await handler.execute(req)
