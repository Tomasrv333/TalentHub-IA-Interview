"""
Admin Router (US29)
01. GET  /admin/settings          Lista toda la configuración.
02. PUT  /admin/settings/{key}    Actualiza un valor sin reiniciar (AC29.1).
Requiere autenticación JWT.
"""

from __future__ import annotations

from typing import Annotated

from fastapi import APIRouter, Depends, status

from aura_interviewer.api.dependencies import get_current_user, get_supabase_client
from aura_interviewer.application.common.models import ApiResponse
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
