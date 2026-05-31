"""
Recruiter Repository — Supabase Implementation
01. get_by_id. Fetches one row from recruiter_profiles by UUID.
02. upsert. Inserts or updates the recruiter_profiles row for the given user.
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

import structlog
from supabase import AsyncClient

from aura_interviewer.core.entities.models import Recruiter
from aura_interviewer.core.exceptions import ExternalServiceException
from aura_interviewer.core.interfaces.repositories.base import IRecruiterRepository

logger = structlog.get_logger(__name__)

_TABLE = "recruiter_profiles"


class SupabaseRecruiterRepository(IRecruiterRepository):
    def __init__(self, client: AsyncClient) -> None:
        self._client = client

    async def get_by_id(self, recruiter_id: UUID) -> Recruiter | None:
        try:
            res = (
                await self._client.table(_TABLE)
                .select("*")
                .eq("id", str(recruiter_id))
                .maybe_single()
                .execute()
            )
            if res is None or not res.data:
                return None
            return self._row_to_entity(res.data)
        except Exception as exc:
            logger.error("recruiter_repo.get_by_id.error", id=str(recruiter_id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def upsert(self, recruiter: Recruiter) -> Recruiter:
        now = datetime.now(timezone.utc).isoformat()
        payload = {
            "id": str(recruiter.id),
            "company_name": recruiter.company_name,
            "logo_url": recruiter.logo_url,
            "updated_at": now,
        }
        try:
            res = (
                await self._client.table(_TABLE)
                .upsert(payload, on_conflict="id")
                .execute()
            )
            return self._row_to_entity(res.data[0])
        except Exception as exc:
            logger.error("recruiter_repo.upsert.error", id=str(recruiter.id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    @staticmethod
    def _row_to_entity(row: dict) -> Recruiter:
        return Recruiter(
            id=UUID(row["id"]),
            email="",
            company_name=row.get("company_name", ""),
            logo_url=row.get("logo_url"),
            created_at=datetime.fromisoformat(row["created_at"]),
            updated_at=datetime.fromisoformat(row["updated_at"]),
        )
