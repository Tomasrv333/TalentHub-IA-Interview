"""
Job Posting Repository — Supabase Implementation
01. get_by_id. Fetches a job posting by UUID.
02. get_by_recruiter. Lists all job postings for a recruiter.
03. create. Inserts a new job posting row.
04. update. Updates an existing job posting row.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

import structlog
from supabase import AsyncClient

from aura_interviewer.core.entities.models import InterviewLanguage, JobPosting, JobStatus
from aura_interviewer.core.exceptions import ExternalServiceException
from aura_interviewer.core.interfaces.repositories.base import IJobPostingRepository

logger = structlog.get_logger(__name__)

_TABLE = "job_postings"


class SupabaseJobPostingRepository(IJobPostingRepository):
    def __init__(self, client: AsyncClient) -> None:
        self._client = client

    async def get_by_id(self, job_id: UUID) -> JobPosting | None:
        try:
            res = (
                await self._client.table(_TABLE)
                .select("*")
                .eq("id", str(job_id))
                .maybe_single()
                .execute()
            )
            return self._row_to_entity(res.data) if res and res.data else None
        except Exception as exc:
            logger.error("job_repo.get_by_id.error", id=str(job_id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def get_by_recruiter(self, recruiter_id: UUID) -> list[JobPosting]:
        try:
            res = (
                await self._client.table(_TABLE)
                .select("*")
                .eq("recruiter_id", str(recruiter_id))
                .order("created_at", desc=True)
                .execute()
            )
            return [self._row_to_entity(row) for row in (res.data or [])]
        except Exception as exc:
            logger.error("job_repo.get_by_recruiter.error", recruiter_id=str(recruiter_id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def create(self, job: JobPosting) -> JobPosting:
        payload = {
            "id": str(job.id),
            "recruiter_id": str(job.recruiter_id),
            "title": job.title,
            "description": job.description,
            "tech_stack": job.tech_stack,
            "language": job.language.value,
            "status": job.status.value,
        }
        try:
            res = await self._client.table(_TABLE).insert(payload).execute()
            return self._row_to_entity(res.data[0])
        except Exception as exc:
            logger.error("job_repo.create.error", error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def update(self, job: JobPosting) -> JobPosting:
        payload = {
            "title": job.title,
            "description": job.description,
            "tech_stack": job.tech_stack,
            "language": job.language.value,
            "status": job.status.value,
        }
        try:
            res = (
                await self._client.table(_TABLE)
                .update(payload)
                .eq("id", str(job.id))
                .execute()
            )
            return self._row_to_entity(res.data[0])
        except Exception as exc:
            logger.error("job_repo.update.error", id=str(job.id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    @staticmethod
    def _row_to_entity(row: dict) -> JobPosting:
        return JobPosting(
            id=UUID(row["id"]),
            recruiter_id=UUID(row["recruiter_id"]),
            title=row["title"],
            description=row["description"],
            tech_stack=row["tech_stack"],
            language=InterviewLanguage(row.get("language", "es")),
            status=JobStatus(row.get("status", "active")),
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )
