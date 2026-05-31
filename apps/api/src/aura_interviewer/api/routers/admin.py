"""
Admin Router (US29 + US30)
01. GET  /admin/settings          Lista toda la configuración (US29).
02. PUT  /admin/settings/{key}    Actualiza un valor sin reiniciar (US29 AC29.1).
03. POST /admin/cleanup           Fuerza limpieza de sesiones huérfanas (US30).
Requiere autenticación JWT.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from aura_interviewer.api.dependencies import get_current_user, get_supabase_client
from aura_interviewer.infrastructure.background.cleanup_service import run_cleanup
from aura_interviewer.application.common.models import ApiResponse
from pydantic import BaseModel


class CleanupResult(BaseModel):
    deleted: int
from aura_interviewer.application.features.auth.settings_handlers import (
    GetSettingsHandler,
    SettingItem,
    SettingsRepository,
    UpdateSettingHandler,
    UpdateSettingRequest,
)

router = APIRouter(prefix="/admin", tags=["admin"])

_User = Annotated[dict, Depends(get_current_user)]


def _get_settings_repo(client=Depends(get_supabase_client)) -> SettingsRepository:
    return SettingsRepository(client)


@router.get(
    "/settings",
    response_model=ApiResponse[list[SettingItem]],
    status_code=status.HTTP_200_OK,
    summary="Lista toda la configuración del sistema.",
)
async def get_settings(
    _user: _User = None,
    repo: SettingsRepository = Depends(_get_settings_repo),
) -> ApiResponse[list[SettingItem]]:
    result = await GetSettingsHandler(repo).execute()
    return ApiResponse.ok(result)


@router.put(
    "/settings/{key}",
    response_model=ApiResponse[SettingItem],
    status_code=status.HTTP_200_OK,
    summary="Actualiza un parámetro de configuración sin reiniciar el backend (AC29.1).",
)
async def update_setting(
    key: str,
    req: UpdateSettingRequest,
    _user: _User = None,
    repo: SettingsRepository = Depends(_get_settings_repo),
) -> ApiResponse[SettingItem]:
    result = await UpdateSettingHandler(repo).execute(key, req)
    return ApiResponse.ok(result)


@router.post(
    "/cleanup",
    response_model=ApiResponse[CleanupResult],
    status_code=status.HTTP_200_OK,
    summary="Fuerza la limpieza inmediata de sesiones huérfanas >24h (US30).",
)
async def trigger_cleanup(
    _user: _User = None,
    client=Depends(get_supabase_client),
) -> ApiResponse[CleanupResult]:
    deleted = await run_cleanup(client)
    return ApiResponse.ok(CleanupResult(deleted=deleted))
