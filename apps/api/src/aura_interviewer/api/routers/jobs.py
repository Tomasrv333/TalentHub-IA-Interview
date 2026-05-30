"""
Jobs Router
01. POST   /jobs            Crea una vacante (201).
02. GET    /jobs            Lista todas las vacantes del reclutador.
03. GET    /jobs/{id}       Obtiene una vacante por ID.
04. PUT    /jobs/{id}       Actualiza título/descripción/stack (no cierre).
05. PATCH  /jobs/{id}/status Cambia el estado (active/closed/archived).
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, status

from aura_interviewer.api.dependencies import get_current_user, get_job_repository
from aura_interviewer.application.common.models import ApiResponse
from aura_interviewer.application.features.jobs.dtos import (
    ChangeStatusRequest,
    CreateJobRequest,
    JobResponse,
    UpdateJobRequest,
)
from aura_interviewer.application.features.jobs.handlers import (
    ChangeJobStatusHandler,
    CreateJobHandler,
    GetJobHandler,
    GetJobsHandler,
    UpdateJobHandler,
)
from aura_interviewer.core.entities.models import JobStatus
from aura_interviewer.core.exceptions import ValidationException
from aura_interviewer.core.interfaces.repositories.base import IJobPostingRepository

router = APIRouter(prefix="/jobs", tags=["jobs"])

_Repo = Annotated[IJobPostingRepository, Depends(get_job_repository)]
_User = Annotated[dict, Depends(get_current_user)]


@router.post("", response_model=ApiResponse[JobResponse], status_code=status.HTTP_201_CREATED,
             summary="Crea una nueva vacante.")
async def create_job(req: CreateJobRequest, current_user: _User = None, repo: _Repo = None) -> ApiResponse[JobResponse]:
    return ApiResponse.ok(await CreateJobHandler(repo).execute(UUID(current_user["sub"]), req))


@router.get("", response_model=ApiResponse[list[JobResponse]], status_code=status.HTTP_200_OK,
            summary="Lista las vacantes del reclutador autenticado.")
async def list_jobs(current_user: _User = None, repo: _Repo = None) -> ApiResponse[list[JobResponse]]:
    return ApiResponse.ok(await GetJobsHandler(repo).execute(UUID(current_user["sub"])))


@router.get("/{job_id}", response_model=ApiResponse[JobResponse], status_code=status.HTTP_200_OK,
            summary="Obtiene una vacante por ID.")
async def get_job(job_id: UUID, current_user: _User = None, repo: _Repo = None) -> ApiResponse[JobResponse]:
    return ApiResponse.ok(await GetJobHandler(repo).execute(UUID(current_user["sub"]), job_id))


@router.put("/{job_id}", response_model=ApiResponse[JobResponse], status_code=status.HTTP_200_OK,
            summary="Actualiza título, descripción y stack de una vacante activa.")
async def update_job(job_id: UUID, req: UpdateJobRequest, current_user: _User = None, repo: _Repo = None) -> ApiResponse[JobResponse]:
    return ApiResponse.ok(await UpdateJobHandler(repo).execute(UUID(current_user["sub"]), job_id, req))


@router.patch("/{job_id}/status", response_model=ApiResponse[JobResponse], status_code=status.HTTP_200_OK,
              summary="Cambia el estado de una vacante (active/closed/archived).")
async def change_job_status(job_id: UUID, req: ChangeStatusRequest, current_user: _User = None, repo: _Repo = None) -> ApiResponse[JobResponse]:
    try:
        new_status = JobStatus(req.status)
    except ValueError:
        raise ValidationException(f"Estado inválido: '{req.status}'. Válidos: active, closed, archived.")
    return ApiResponse.ok(await ChangeJobStatusHandler(repo).execute(UUID(current_user["sub"]), job_id, new_status))
