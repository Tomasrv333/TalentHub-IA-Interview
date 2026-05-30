"""
Jobs Router
01. POST /jobs. Creates a new job posting for the authenticated recruiter.
    Returns 201 Created on success (AC03.2).
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from aura_interviewer.api.dependencies import get_current_user, get_job_repository
from aura_interviewer.application.common.models import ApiResponse
from aura_interviewer.application.features.jobs.dtos import CreateJobRequest, JobResponse
from aura_interviewer.application.features.jobs.handlers import CreateJobHandler
from aura_interviewer.core.interfaces.repositories.base import IJobPostingRepository

router = APIRouter(prefix="/jobs", tags=["jobs"])


@router.post(
    "",
    response_model=ApiResponse[JobResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Crea una nueva vacante para el reclutador autenticado.",
)
async def create_job(
    req: CreateJobRequest,
    current_user: Annotated[dict, Depends(get_current_user)] = None,
    repo: Annotated[IJobPostingRepository, Depends(get_job_repository)] = None,
) -> ApiResponse[JobResponse]:
    handler = CreateJobHandler(repo=repo)
    result = await handler.execute(UUID(current_user["sub"]), req)
    return ApiResponse.ok(result)
