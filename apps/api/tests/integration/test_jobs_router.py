"""
Integration Tests — POST /api/v1/jobs
"""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

import pytest
from fastapi.testclient import TestClient

from aura_interviewer.api.app import create_app
from aura_interviewer.api.dependencies import get_current_user, get_job_repository
from aura_interviewer.core.entities.models import InterviewLanguage, JobPosting, JobStatus

RECRUITER_ID = uuid4()
FAKE_TOKEN = "Bearer fake.jwt.token"


def _mock_user():
    return {"sub": str(RECRUITER_ID), "email": "recruiter@test.com"}


def _mock_job(**kwargs):
    defaults = dict(
        id=uuid4(),
        recruiter_id=RECRUITER_ID,
        title="Backend Engineer",
        description="Build scalable APIs",
        tech_stack="Python, FastAPI",
        language=InterviewLanguage.SPANISH,
        status=JobStatus.ACTIVE,
        created_at=MagicMock(),
        updated_at=MagicMock(),
    )
    defaults.update(kwargs)
    return JobPosting(**defaults)


@pytest.fixture
def client():
    app = create_app()
    mock_repo = AsyncMock()
    mock_repo.create.return_value = _mock_job()

    app.dependency_overrides[get_current_user] = _mock_user
    app.dependency_overrides[get_job_repository] = lambda: mock_repo

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()


def test_post_job_returns_201_with_data(client):
    response = client.post(
        "/api/v1/jobs",
        headers={"Authorization": FAKE_TOKEN},
        json={
            "title": "Backend Engineer",
            "description": "Build scalable APIs",
            "tech_stack": "Python, FastAPI",
        },
    )
    assert response.status_code == 201
    body = response.json()
    assert body["data"]["title"] == "Backend Engineer"
    assert body["errors"] is None


def test_post_job_without_auth_returns_401():
    app = create_app()
    with TestClient(app) as c:
        response = c.post(
            "/api/v1/jobs",
            json={"title": "Dev", "description": "desc", "tech_stack": "Python"},
        )
    assert response.status_code == 401


def test_post_job_missing_field_returns_400(client):
    response = client.post(
        "/api/v1/jobs",
        headers={"Authorization": FAKE_TOKEN},
        json={"title": "  ", "description": "desc", "tech_stack": "Python"},
    )
    assert response.status_code == 400


@pytest.fixture
def client_with_job():
    """Client with a pre-configured job in the mock repository."""
    app = create_app()
    job = _mock_job()
    mock_repo = AsyncMock()
    mock_repo.get_by_recruiter.return_value = [job]
    mock_repo.get_by_id.return_value = job
    mock_repo.update.return_value = job

    app.dependency_overrides[get_current_user] = _mock_user
    app.dependency_overrides[get_job_repository] = lambda: mock_repo

    with TestClient(app) as c:
        yield c, job

    app.dependency_overrides.clear()


def test_get_jobs_returns_200_with_list(client_with_job):
    c, job = client_with_job
    response = c.get("/api/v1/jobs", headers={"Authorization": FAKE_TOKEN})
    assert response.status_code == 200
    body = response.json()
    assert isinstance(body["data"], list)
    assert len(body["data"]) == 1
    assert body["data"][0]["title"] == "Backend Engineer"


def test_get_jobs_without_auth_returns_401():
    app = create_app()
    with TestClient(app) as c:
        response = c.get("/api/v1/jobs")
    assert response.status_code == 401


def test_get_job_by_id_returns_200(client_with_job):
    c, job = client_with_job
    response = c.get(f"/api/v1/jobs/{job.id}", headers={"Authorization": FAKE_TOKEN})
    assert response.status_code == 200
    body = response.json()
    assert body["data"]["id"] == str(job.id)


def test_patch_job_status_to_closed_returns_200(client_with_job):
    """AC06.2 — cambio de estado retorna 200 con datos actualizados."""
    c, job = client_with_job
    response = c.patch(
        f"/api/v1/jobs/{job.id}/status",
        headers={"Authorization": FAKE_TOKEN},
        json={"status": "closed"},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["errors"] is None


def test_patch_job_status_invalid_value_returns_400(client_with_job):
    c, job = client_with_job
    response = c.patch(
        f"/api/v1/jobs/{job.id}/status",
        headers={"Authorization": FAKE_TOKEN},
        json={"status": "invalid_status"},
    )
    assert response.status_code == 400


def test_put_job_updates_job_returns_200(client_with_job):
    """AC04.1 — cambios reflejados en la respuesta."""
    c, job = client_with_job
    response = c.put(
        f"/api/v1/jobs/{job.id}",
        headers={"Authorization": FAKE_TOKEN},
        json={
            "title": "Updated Title",
            "description": "Updated description",
            "tech_stack": "Python, FastAPI, Docker",
        },
    )
    assert response.status_code == 200
    body = response.json()
    assert body["errors"] is None
