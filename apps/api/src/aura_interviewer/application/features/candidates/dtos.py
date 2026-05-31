"""DTOs for the candidates feature (US09 + US10)."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CvUploadResponse(BaseModel):
    cv_url: str
    cv_text: str


class CreateCandidateRequest(BaseModel):
    job_posting_id: UUID
    full_name: str
    email: str
    cv_url: str | None = None
    cv_text: str | None = None


class CandidateResponse(BaseModel):
    id: UUID
    job_posting_id: UUID
    full_name: str
    email: str
    cv_url: str | None
    applied_at: datetime
