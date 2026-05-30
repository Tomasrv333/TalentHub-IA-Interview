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
