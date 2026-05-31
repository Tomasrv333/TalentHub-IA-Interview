"""
Unit Tests — UpdateProfileHandler
Tests run without a real DB or HTTP calls (all dependencies mocked).
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import UUID, uuid4

import pytest

from aura_interviewer.application.features.profile.dtos import UpdateProfileRequest
from aura_interviewer.application.features.profile.handlers import UpdateProfileHandler
from aura_interviewer.core.entities.models import Recruiter


RECRUITER_ID = uuid4()


def _make_handler(repo=None, storage=None):
    repo = repo or AsyncMock()
    storage = storage or AsyncMock()
    return UpdateProfileHandler(repo=repo, storage=storage), repo, storage


@pytest.mark.asyncio
async def test_update_profile_without_logo_updates_name():
    handler, repo, storage = _make_handler()
    repo.upsert.return_value = Recruiter(
        id=RECRUITER_ID,
        email="r@test.com",
        company_name="Acme",
        logo_url=None,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )

    req = UpdateProfileRequest(company_name="Acme")
    result = await handler.execute(RECRUITER_ID, req)

    repo.upsert.assert_awaited_once()
    storage.upload.assert_not_awaited()
    assert result.company_name == "Acme"
    assert result.logo_url is None


@pytest.mark.asyncio
async def test_update_profile_with_logo_uploads_to_storage():
    handler, repo, storage = _make_handler()
    logo_url = "https://supabase.co/storage/v1/logos/logo.png"
    storage.upload.return_value = logo_url
    repo.upsert.return_value = Recruiter(
        id=RECRUITER_ID,
        email="r@test.com",
        company_name="Beta Corp",
        logo_url=logo_url,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )

    req = UpdateProfileRequest(
        company_name="Beta Corp",
        logo_bytes=b"fake-image-bytes",
        logo_content_type="image/png",
    )
    result = await handler.execute(RECRUITER_ID, req)

    storage.upload.assert_awaited_once()
    call_kwargs = storage.upload.call_args
    assert call_kwargs.kwargs["bucket"] == "logos"
    assert str(RECRUITER_ID) in call_kwargs.kwargs["path"]
    repo.upsert.assert_awaited_once()
    assert result.logo_url == logo_url


@pytest.mark.asyncio
async def test_update_profile_upserts_recruiter_entity_with_correct_id():
    handler, repo, storage = _make_handler()
    repo.upsert.return_value = Recruiter(
        id=RECRUITER_ID,
        email="r@test.com",
        company_name="TechCo",
        logo_url=None,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )

    req = UpdateProfileRequest(company_name="TechCo")
    await handler.execute(RECRUITER_ID, req)

    upserted: Recruiter = repo.upsert.call_args.args[0]
    assert upserted.id == RECRUITER_ID
    assert upserted.company_name == "TechCo"
