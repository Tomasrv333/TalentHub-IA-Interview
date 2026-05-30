"""
Jobs Use-Case
01. CreateJobHandler. Validates required fields and persists a new JobPosting.
    Validation is intentionally in the handler (business rule), not in the router.
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

import structlog

from aura_interviewer.application.features.jobs.dtos import CreateJobRequest, JobResponse
from aura_interviewer.core.entities.models import InterviewLanguage, JobPosting, JobStatus
from aura_interviewer.core.exceptions import ValidationException
from aura_interviewer.core.interfaces.repositories.base import IJobPostingRepository

logger = structlog.get_logger(__name__)


class CreateJobHandler:
    def __init__(self, repo: IJobPostingRepository) -> None:
        self._repo = repo

    async def execute(self, recruiter_id: UUID, req: CreateJobRequest) -> JobResponse:
        if not req.title.strip():
            raise ValidationException("El título es obligatorio.")
        if not req.description.strip():
            raise ValidationException("La descripción es obligatoria.")
        if not req.tech_stack.strip():
            raise ValidationException("El stack tecnológico es obligatorio.")

        now = datetime.now(timezone.utc)
        language = InterviewLanguage(req.language) if req.language in InterviewLanguage._value2member_map_ else InterviewLanguage.SPANISH

        job = JobPosting(
            id=uuid4(),
            recruiter_id=recruiter_id,
            title=req.title.strip(),
            description=req.description.strip(),
            tech_stack=req.tech_stack.strip(),
            language=language,
            status=JobStatus.ACTIVE,
            created_at=now,
            updated_at=now,
        )
        saved = await self._repo.create(job)

        logger.info("job.created", job_id=str(saved.id), recruiter_id=str(recruiter_id))
        return JobResponse(
            id=saved.id,
            recruiter_id=saved.recruiter_id,
            title=saved.title,
            description=saved.description,
            tech_stack=saved.tech_stack,
            language=saved.language,
            status=saved.status,
            created_at=saved.created_at,
        )
