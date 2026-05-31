"""
FastAPI application factory.
Middleware order matters: ExceptionMiddleware must wrap everything so no exception escapes unhandled.
"""

from __future__ import annotations

import structlog
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from aura_interviewer.api.middleware.exception_handler import ExceptionMiddleware
from aura_interviewer.api.routers import candidates, health, jobs, profile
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

    # Middleware — outermost first
    app.add_middleware(ExceptionMiddleware)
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

    logger.info("app.ready", environment=settings.environment)
    return app
