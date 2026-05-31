"""Unit Tests — GetSettingsHandler + UpdateSettingHandler (US29)."""

from __future__ import annotations

from unittest.mock import AsyncMock
import pytest

from aura_interviewer.application.features.auth.settings_handlers import (
    GetSettingsHandler,
    SettingItem,
    SettingsRepository,
    UpdateSettingHandler,
    UpdateSettingRequest,
)
from aura_interviewer.core.exceptions import NotFoundException, ValidationException


def _make_repo(items=None):
    repo = AsyncMock(spec=SettingsRepository)
    repo.get_all.return_value = items or [
        SettingItem(key="llm_temperature", value="0.7", description="Temperatura"),
        SettingItem(key="interview_max_turns", value="5", description="Max turnos"),
    ]
    return repo


class TestGetSettingsHandler:
    async def test_returns_all_settings(self):
        repo = _make_repo()
        result = await GetSettingsHandler(repo).execute()
        assert len(result) == 2
        assert result[0].key == "llm_temperature"


class TestUpdateSettingHandler:
    async def test_updates_existing_setting(self):
        repo = _make_repo()
        repo.get.return_value = SettingItem(key="interview_max_turns", value="5")
        repo.update.return_value = SettingItem(key="interview_max_turns", value="7")

        result = await UpdateSettingHandler(repo).execute(
            "interview_max_turns", UpdateSettingRequest(value="7")
        )
        assert result.value == "7"
        repo.update.assert_awaited_once_with("interview_max_turns", "7")

    async def test_missing_key_raises_not_found(self):
        repo = _make_repo()
        repo.get.return_value = None
        with pytest.raises(NotFoundException):
            await UpdateSettingHandler(repo).execute("nonexistent", UpdateSettingRequest(value="x"))

    async def test_temperature_out_of_range_raises_validation(self):
        """AC29.2 — temperatura entre 0.0 y 1.0."""
        repo = _make_repo()
        repo.get.return_value = SettingItem(key="llm_temperature", value="0.7")
        with pytest.raises(ValidationException, match="0.0"):
            await UpdateSettingHandler(repo).execute(
                "llm_temperature", UpdateSettingRequest(value="2.5")
            )

    async def test_temperature_not_number_raises_validation(self):
        repo = _make_repo()
        repo.get.return_value = SettingItem(key="llm_temperature", value="0.7")
        with pytest.raises(ValidationException, match="número"):
            await UpdateSettingHandler(repo).execute(
                "llm_temperature", UpdateSettingRequest(value="hot")
            )

    async def test_valid_temperature_updates_successfully(self):
        """AC29.2 — 0.9 es válido."""
        repo = _make_repo()
        repo.get.return_value = SettingItem(key="llm_temperature", value="0.7")
        repo.update.return_value = SettingItem(key="llm_temperature", value="0.9")
        result = await UpdateSettingHandler(repo).execute(
            "llm_temperature", UpdateSettingRequest(value="0.9")
        )
        assert result.value == "0.9"
