"""
FastAPI application factory.
Exception handling uses add_exception_handler() (not BaseHTTPMiddleware) to avoid
the Starlette bug where exceptions escape middleware during multipart/streaming reads.
"""

from __future__ import annotations

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from aura_interviewer.api.middleware.exception_handler import register_exception_handlers
from aura_interviewer.api.routers import admin, candidates, health, interview, jobs, profile
from aura_interviewer.infrastructure.config import get_settings

logger = structlog.get_logger(__name__)


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Aura Interviewer API",
        description="AI-powered technical interview orchestration backend",
        version="0.1.0",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
    )

    # Exception handlers — registrados antes del CORS para cubrir cualquier error
    register_exception_handlers(app)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    # Routers
    app.include_router(health.router)
    app.include_router(profile.router, prefix="/api/v1")
    app.include_router(jobs.router, prefix="/api/v1")
    app.include_router(candidates.router, prefix="/api/v1")
    app.include_router(interview.router, prefix="/api/v1")
    app.include_router(admin.router, prefix="/api/v1")

    logger.info("app.ready", environment=settings.environment)
    return app
