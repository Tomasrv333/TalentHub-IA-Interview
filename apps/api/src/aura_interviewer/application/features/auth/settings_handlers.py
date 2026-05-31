"""
Admin Settings Use-Cases (US29)
01. GetSettingsHandler.    Retorna todos los pares clave-valor de app_settings.
02. UpdateSettingHandler.  Actualiza un valor sin reiniciar el backend (AC29.1).
    Valida temperatura entre 0.0 y 1.0 (AC29.2).
"""

from __future__ import annotations

import structlog
from pydantic import BaseModel

from aura_interviewer.core.exceptions import NotFoundException, ValidationException

logger = structlog.get_logger(__name__)

_TEMPERATURE_KEY = "llm_temperature"


class SettingItem(BaseModel):
    key: str
    value: str
    description: str | None = None


class UpdateSettingRequest(BaseModel):
    value: str


class SettingsRepository:
    """Simple async wrapper sobre Supabase para la tabla app_settings."""

    def __init__(self, client) -> None:
        self._client = client

    async def get_all(self) -> list[SettingItem]:
        from aura_interviewer.core.exceptions import ExternalServiceException
        try:
            res = await self._client.table("app_settings").select("*").order("key").execute()
            return [SettingItem(**row) for row in (res.data or [])]
        except Exception as exc:
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def get(self, key: str) -> SettingItem | None:
        from aura_interviewer.core.exceptions import ExternalServiceException
        try:
            res = (
                await self._client.table("app_settings")
                .select("*")
                .eq("key", key)
                .maybe_single()
                .execute()
            )
            return SettingItem(**res.data) if res and res.data else None
        except Exception as exc:
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def update(self, key: str, value: str) -> SettingItem:
        from aura_interviewer.core.exceptions import ExternalServiceException
        try:
            res = (
                await self._client.table("app_settings")
                .update({"value": value, "updated_at": "now()"})
                .eq("key", key)
                .execute()
            )
            return SettingItem(**res.data[0])
        except Exception as exc:
            raise ExternalServiceException("Supabase DB", str(exc)) from exc


class GetSettingsHandler:
    def __init__(self, repo: SettingsRepository) -> None:
        self._repo = repo

    async def execute(self) -> list[SettingItem]:
        return await self._repo.get_all()


class UpdateSettingHandler:
    def __init__(self, repo: SettingsRepository) -> None:
        self._repo = repo

    async def execute(self, key: str, req: UpdateSettingRequest) -> SettingItem:
        existing = await self._repo.get(key)
        if not existing:
            raise NotFoundException(f"Configuración '{key}' no encontrada.")

        # AC29.2 — validar temperatura
        if key == _TEMPERATURE_KEY:
            try:
                temp = float(req.value)
            except ValueError:
                raise ValidationException("La temperatura debe ser un número decimal.")
            if not 0.0 <= temp <= 1.0:
                raise ValidationException("La temperatura debe estar entre 0.0 y 1.0.")

        updated = await self._repo.update(key, req.value)
        logger.info("setting.updated", key=key, value=req.value)
        return updated
