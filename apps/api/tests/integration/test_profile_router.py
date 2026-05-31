"""
Integration Tests — PUT /api/v1/profile
Uses FastAPI TestClient; Supabase calls are mocked via dependency overrides.
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from aura_interviewer.api.app import create_app
from aura_interviewer.api.dependencies import get_current_user, get_recruiter_repository, get_storage_service
from aura_interviewer.core.entities.models import Recruiter

RECRUITER_ID = uuid4()
FAKE_TOKEN = "Bearer fake.jwt.token"


def _mock_user():
    return {"sub": str(RECRUITER_ID), "email": "recruiter@test.com"}


def _mock_recruiter(company_name="Test Corp", logo_url=None):
    return Recruiter(
        id=RECRUITER_ID,
        email="recruiter@test.com",
        company_name=company_name,
        logo_url=logo_url,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )


@pytest.fixture
def client():
    app = create_app()

    mock_repo = AsyncMock()
    mock_storage = AsyncMock()
    mock_repo.upsert.return_value = _mock_recruiter("Test Corp")

    app.dependency_overrides[get_current_user] = _mock_user
    app.dependency_overrides[get_recruiter_repository] = lambda: mock_repo
    app.dependency_overrides[get_storage_service] = lambda: mock_storage

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


def test_put_profile_returns_200(client):
    response = client.put(
        "/api/v1/profile",
        headers={"Authorization": FAKE_TOKEN},
        data={"company_name": "Test Corp"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["company_name"] == "Test Corp"
    assert body["errors"] is None


def test_put_profile_without_auth_returns_401():
    app = create_app()
    with TestClient(app) as c:
        response = c.put("/api/v1/profile", data={"company_name": "No Auth"})
    assert response.status_code == 401


def test_get_profile_returns_200_with_data():
    """GET /profile retorna el perfil del reclutador autenticado."""
    app = create_app()
    mock_repo = AsyncMock()
    mock_repo.get_by_id.return_value = _mock_recruiter("My Company", "https://example.com/logo.png")

    app.dependency_overrides[get_current_user] = _mock_user
    app.dependency_overrides[get_recruiter_repository] = lambda: mock_repo

    with TestClient(app) as c:
        response = c.get("/api/v1/profile", headers={"Authorization": FAKE_TOKEN})

    app.dependency_overrides.clear()
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["company_name"] == "My Company"
    assert body["data"]["logo_url"] == "https://example.com/logo.png"


def test_get_profile_returns_empty_when_no_profile():
    """GET /profile retorna perfil vacío si el reclutador no tiene perfil aún."""
    app = create_app()
    mock_repo = AsyncMock()
    mock_repo.get_by_id.return_value = None

    app.dependency_overrides[get_current_user] = _mock_user
    app.dependency_overrides[get_recruiter_repository] = lambda: mock_repo

    with TestClient(app) as c:
        response = c.get("/api/v1/profile", headers={"Authorization": FAKE_TOKEN})

    app.dependency_overrides.clear()
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["company_name"] == ""


def test_put_profile_with_logo_returns_200(client):
    """PUT /profile con logo cubre el path de lectura de bytes del archivo."""
    logo_bytes = b"%PDF-1.4 fake logo content"
    response = client.put(
        "/api/v1/profile",
        headers={"Authorization": FAKE_TOKEN},
        data={"company_name": "Logo Corp"},
        files={"logo": ("logo.png", logo_bytes, "image/png")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["errors"] is None
