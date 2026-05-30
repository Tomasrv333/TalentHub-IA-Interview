"""
Profile Use-Case
01. UpdateProfileHandler. Updates recruiter's company name and optionally
    uploads a new logo to Supabase Storage before persisting the profile.
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID

import structlog

from aura_interviewer.application.features.profile.dtos import ProfileResponse, UpdateProfileRequest
from aura_interviewer.core.entities.models import Recruiter
from aura_interviewer.core.interfaces.repositories.base import IRecruiterRepository
from aura_interviewer.core.interfaces.services.base import IStorageService

logger = structlog.get_logger(__name__)

_LOGO_BUCKET = "logos"


class UpdateProfileHandler:
    def __init__(self, repo: IRecruiterRepository, storage: IStorageService) -> None:
        self._repo = repo
        self._storage = storage

    async def execute(self, user_id: UUID, req: UpdateProfileRequest) -> ProfileResponse:
        now = datetime.now(timezone.utc)
        logo_url: str | None = None

        existing = await self._repo.get_by_id(user_id)
        if existing:
            logo_url = existing.logo_url

        if req.logo_bytes and req.logo_content_type:
            ext = req.logo_content_type.split("/")[-1]
            path = f"{user_id}/logo.{ext}"
            logo_url = await self._storage.upload(
                content=req.logo_bytes,
                bucket=_LOGO_BUCKET,
                path=path,
                content_type=req.logo_content_type,
            )
            logger.info("profile.logo_uploaded", user_id=str(user_id), path=path)

        recruiter = Recruiter(
            id=user_id,
            email=existing.email if existing else "",
            company_name=req.company_name,
            logo_url=logo_url,
            created_at=existing.created_at if existing else now,
            updated_at=now,
        )
        saved = await self._repo.upsert(recruiter)

        logger.info("profile.updated", user_id=str(user_id))
        return ProfileResponse(id=saved.id, company_name=saved.company_name, logo_url=saved.logo_url)
