"""
Profile Router
01. GET /profile. Returns the current recruiter's profile (company name + logo URL).
02. PUT /profile. Updates the authenticated recruiter's company name and logo.
    Accepts multipart/form-data so the logo file can be sent alongside the text field.
"""

from __future__ import annotations

from typing import Annotated
from uuid import UUID

from fastapi import APIRouter, Depends, File, Form, UploadFile, status

from aura_interviewer.api.dependencies import get_current_user, get_recruiter_repository, get_storage_service
from aura_interviewer.application.common.models import ApiResponse
from aura_interviewer.application.features.profile.dtos import ProfileResponse, UpdateProfileRequest
from aura_interviewer.application.features.profile.handlers import UpdateProfileHandler
from aura_interviewer.core.interfaces.repositories.base import IRecruiterRepository
from aura_interviewer.core.interfaces.services.base import IStorageService

router = APIRouter(prefix="/profile", tags=["profile"])


@router.get(
    "",
    response_model=ApiResponse[ProfileResponse],
    status_code=status.HTTP_200_OK,
    summary="Obtiene el perfil de empresa del reclutador autenticado.",
)
async def get_profile(
    current_user: Annotated[dict, Depends(get_current_user)] = None,
    repo: Annotated[IRecruiterRepository, Depends(get_recruiter_repository)] = None,
) -> ApiResponse[ProfileResponse]:
    recruiter = await repo.get_by_id(UUID(current_user["sub"]))
    if not recruiter:
        return ApiResponse.ok(ProfileResponse(id=UUID(current_user["sub"]), company_name="", logo_url=None))
    return ApiResponse.ok(
        ProfileResponse(id=recruiter.id, company_name=recruiter.company_name, logo_url=recruiter.logo_url)
    )


@router.put(
    "",
    response_model=ApiResponse[ProfileResponse],
    status_code=status.HTTP_200_OK,
    summary="Actualiza el perfil de empresa del reclutador.",
)
async def update_profile(
    company_name: Annotated[str, Form()],
    logo: Annotated[UploadFile | None, File()] = None,
    current_user: Annotated[dict, Depends(get_current_user)] = None,
    repo: Annotated[IRecruiterRepository, Depends(get_recruiter_repository)] = None,
    storage: Annotated[IStorageService, Depends(get_storage_service)] = None,
) -> ApiResponse[ProfileResponse]:
    logo_bytes: bytes | None = None
    logo_content_type: str | None = None

    if logo and logo.filename:
        logo_bytes = await logo.read()
        logo_content_type = logo.content_type or "image/png"

    req = UpdateProfileRequest(
        company_name=company_name,
        logo_bytes=logo_bytes,
        logo_content_type=logo_content_type,
    )

    handler = UpdateProfileHandler(repo=repo, storage=storage)
    result = await handler.execute(UUID(current_user["sub"]), req)
    return ApiResponse.ok(result)
