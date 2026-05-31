"""
Jobs Use-Cases
01. CreateJobHandler. Validates required fields and persists a new JobPosting.
02. GetJobsHandler. Returns all JobPostings for a recruiter, newest first.
03. GetJobHandler. Returns a single JobPosting by ID, enforcing ownership.
04. UpdateJobHandler. Updates title/description/stack; rejects closed vacantes.
05. ChangeJobStatusHandler. Transitions status (active ↔ closed/archived).
06. GetPublicJobHandler. Returns a public view of an active JobPosting (no auth).
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

import structlog

from aura_interviewer.application.features.jobs.dtos import (
    CreateJobRequest,
    JobResponse,
    PublicJobResponse,
    UpdateJobRequest,
)
from aura_interviewer.core.entities.models import InterviewLanguage, JobPosting, JobStatus
from aura_interviewer.core.exceptions import (
    ForbiddenException,
    NotFoundException,
    ValidationException,
)
from aura_interviewer.core.interfaces.repositories.base import ICandidateRepository, IJobPostingRepository, IRecruiterRepository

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
        language = (
            InterviewLanguage(req.language)
            if req.language in InterviewLanguage._value2member_map_
            else InterviewLanguage.SPANISH
        )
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
        return _to_response(saved)


class GetJobsHandler:
    def __init__(self, repo: IJobPostingRepository) -> None:
        self._repo = repo

    async def execute(self, recruiter_id: UUID) -> list[JobResponse]:
        jobs = await self._repo.get_by_recruiter(recruiter_id)
        return [_to_response(j) for j in jobs]


class GetJobHandler:
    def __init__(self, repo: IJobPostingRepository) -> None:
        self._repo = repo

    async def execute(self, recruiter_id: UUID, job_id: UUID) -> JobResponse:
        job = await self._repo.get_by_id(job_id)
        if not job:
            raise NotFoundException(f"Vacante {job_id} no encontrada.")
        if job.recruiter_id != recruiter_id:
            raise ForbiddenException("No tienes acceso a esta vacante.")
        return _to_response(job)


class UpdateJobHandler:
    def __init__(self, repo: IJobPostingRepository) -> None:
        self._repo = repo

    async def execute(self, recruiter_id: UUID, job_id: UUID, req: UpdateJobRequest) -> JobResponse:
        job = await self._repo.get_by_id(job_id)
        if not job:
            raise NotFoundException(f"Vacante {job_id} no encontrada.")
        if job.recruiter_id != recruiter_id:
            raise ForbiddenException("No tienes acceso a esta vacante.")
        if job.status == JobStatus.CLOSED:
            raise ValidationException("No se puede editar una vacante cerrada.")

        if not req.title.strip():
            raise ValidationException("El título es obligatorio.")
        if not req.description.strip():
            raise ValidationException("La descripción es obligatoria.")
        if not req.tech_stack.strip():
            raise ValidationException("El stack tecnológico es obligatorio.")

        updated = JobPosting(
            id=job.id,
            recruiter_id=job.recruiter_id,
            title=req.title.strip(),
            description=req.description.strip(),
            tech_stack=req.tech_stack.strip(),
            language=job.language,
            status=job.status,
            created_at=job.created_at,
            updated_at=datetime.now(timezone.utc),
        )
        saved = await self._repo.update(updated)
        logger.info("job.updated", job_id=str(job_id))
        return _to_response(saved)


class ChangeJobStatusHandler:
    def __init__(self, repo: IJobPostingRepository) -> None:
        self._repo = repo

    async def execute(self, recruiter_id: UUID, job_id: UUID, new_status: JobStatus) -> JobResponse:
        job = await self._repo.get_by_id(job_id)
        if not job:
            raise NotFoundException(f"Vacante {job_id} no encontrada.")
        if job.recruiter_id != recruiter_id:
            raise ForbiddenException("No tienes acceso a esta vacante.")

        updated = JobPosting(
            id=job.id,
            recruiter_id=job.recruiter_id,
            title=job.title,
            description=job.description,
            tech_stack=job.tech_stack,
            language=job.language,
            status=new_status,
            created_at=job.created_at,
            updated_at=datetime.now(timezone.utc),
        )
        saved = await self._repo.update(updated)
        logger.info("job.status_changed", job_id=str(job_id), status=new_status)
        return _to_response(saved)


class GetPublicJobHandler:
    """
    [US07 — Portal Público]
    06. Retorna la vista pública de una vacante activa para candidatos anónimos.
        Solo vacantes con status=ACTIVE son accesibles; cerradas/archivadas → 403.
    """

    def __init__(self, job_repo: IJobPostingRepository, recruiter_repo: IRecruiterRepository) -> None:
        self._job_repo = job_repo
        self._recruiter_repo = recruiter_repo

    async def execute(self, job_id: UUID) -> PublicJobResponse:
        job = await self._job_repo.get_by_id(job_id)
        if not job:
            raise NotFoundException(f"Vacante {job_id} no encontrada.")
        if job.status != JobStatus.ACTIVE:
            raise ForbiddenException("Esta vacante no está disponible.")

        recruiter = await self._recruiter_repo.get_by_id(job.recruiter_id)
        company_name = recruiter.company_name if recruiter else ""
        logo_url = recruiter.logo_url if recruiter else None

        logger.info("job.public_view", job_id=str(job_id))
        return PublicJobResponse(
            id=job.id,
            title=job.title,
            description=job.description,
            tech_stack=job.tech_stack,
            language=job.language,
            company_name=company_name,
            logo_url=logo_url,
        )


def _to_response(job: JobPosting) -> JobResponse:
    return JobResponse(
        id=job.id,
        recruiter_id=job.recruiter_id,
        title=job.title,
        description=job.description,
        tech_stack=job.tech_stack,
        language=job.language,
        status=job.status,
        created_at=job.created_at,
    )
