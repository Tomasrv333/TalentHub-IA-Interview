"""DTOs for the recruiter profile feature."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class UpdateProfileRequest(BaseModel):
    company_name: str
    logo_bytes: bytes | None = None
    logo_content_type: str | None = None


class ProfileResponse(BaseModel):
    id: UUID
    company_name: str
    logo_url: str | None
