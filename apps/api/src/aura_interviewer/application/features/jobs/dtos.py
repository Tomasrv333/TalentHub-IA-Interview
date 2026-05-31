"""DTOs for the job postings feature."""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel


class CreateJobRequest(BaseModel):
    title: str
    description: str
    tech_stack: str
    language: str = "es"


class UpdateJobRequest(BaseModel):
    title: str
    description: str
    tech_stack: str


class ChangeStatusRequest(BaseModel):
    status: str  # "active" | "closed" | "archived"


class JobResponse(BaseModel):
    id: UUID
    recruiter_id: UUID
    title: str
    description: str
    tech_stack: str
    language: str
    status: str
    created_at: datetime


class PublicJobResponse(BaseModel):
    """Respuesta pública de una vacante activa — no incluye recruiter_id ni status."""
    id: UUID
    title: str
    description: str
    tech_stack: str
    language: str
    company_name: str
    logo_url: str | None
