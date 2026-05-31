"""
Candidate Repository — Supabase Implementation (US10)
01. get_by_id. Obtiene un candidato por UUID.
02. exists_by_email_and_job. Verifica unicidad email+vacante (AC10.1).
03. get_by_job. Lista candidatos de una vacante ordenados por applied_at.
04. create. Inserta un nuevo candidato.
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

import structlog
from supabase import AsyncClient

from aura_interviewer.core.entities.models import Candidate
from aura_interviewer.core.exceptions import ExternalServiceException
from aura_interviewer.core.interfaces.repositories.base import ICandidateRepository

logger = structlog.get_logger(__name__)

_TABLE = "candidates"


class SupabaseCandidateRepository(ICandidateRepository):
    def __init__(self, client: AsyncClient) -> None:
        self._client = client

    async def get_by_id(self, candidate_id: UUID) -> Candidate | None:
        try:
            res = (
                await self._client.table(_TABLE)
                .select("*")
                .eq("id", str(candidate_id))
                .maybe_single()
                .execute()
            )
            return self._row_to_entity(res.data) if res and res.data else None
        except Exception as exc:
            logger.error("candidate_repo.get_by_id.error", id=str(candidate_id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def exists_by_email_and_job(self, email: str, job_posting_id: UUID) -> bool:
        try:
            res = (
                await self._client.table(_TABLE)
                .select("id")
                .eq("email", email)
                .eq("job_posting_id", str(job_posting_id))
                .maybe_single()
                .execute()
            )
            return res is not None and res.data is not None
        except Exception as exc:
            logger.error("candidate_repo.exists.error", email=email, error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def get_by_job(self, job_posting_id: UUID) -> list[Candidate]:
        try:
            res = (
                await self._client.table(_TABLE)
                .select("*")
                .eq("job_posting_id", str(job_posting_id))
                .order("applied_at", desc=False)
                .execute()
            )
            return [self._row_to_entity(row) for row in (res.data or [])]
        except Exception as exc:
            logger.error("candidate_repo.get_by_job.error", job_id=str(job_posting_id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def create(self, candidate: Candidate) -> Candidate:
        payload = {
            "id": str(candidate.id),
            "job_posting_id": str(candidate.job_posting_id),
            "full_name": candidate.full_name,
            "email": candidate.email,
            "cv_url": candidate.cv_url,
            "cv_text": candidate.cv_text,
        }
        try:
            res = await self._client.table(_TABLE).insert(payload).execute()
            return self._row_to_entity(res.data[0])
        except Exception as exc:
            logger.error("candidate_repo.create.error", error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    @staticmethod
    def _row_to_entity(row: dict) -> Candidate:
        return Candidate(
            id=UUID(row["id"]),
            job_posting_id=UUID(row["job_posting_id"]),
            full_name=row["full_name"],
            email=row["email"],
            cv_url=row.get("cv_url"),
            cv_text=row.get("cv_text"),
            applied_at=datetime.fromisoformat(row["applied_at"]),
        )
