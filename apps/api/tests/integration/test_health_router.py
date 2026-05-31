"""Integration Tests — GET /api/v1/health + exception handler coverage"""

from unittest.mock import patch
from fastapi.testclient import TestClient
from aura_interviewer.api.app import create_app
from aura_interviewer.api.dependencies import get_job_repository


def test_health_returns_200():
    with TestClient(create_app()) as c:
        response = c.get("/api/v1/health")
    assert response.status_code == 200


def test_unhandled_exception_returns_500():
    """Cubre el handler genérico de Exception → 500."""
    app = create_app()
    mock_repo = __import__("unittest.mock", fromlist=["AsyncMock"]).AsyncMock()
    mock_repo.get_by_recruiter.side_effect = RuntimeError("error inesperado")
    from aura_interviewer.api.dependencies import get_current_user
    app.dependency_overrides[get_current_user] = lambda: {"sub": str(__import__("uuid").uuid4()), "email": "t@t.com"}
    app.dependency_overrides[get_job_repository] = lambda: mock_repo

    with TestClient(app, raise_server_exceptions=False) as c:
        response = c.get("/api/v1/jobs")

    app.dependency_overrides.clear()
    assert response.status_code == 500
