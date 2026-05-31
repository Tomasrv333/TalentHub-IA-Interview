"""
FastAPI application factory.
Exception handling uses add_exception_handler() (not BaseHTTPMiddleware) to avoid
the Starlette bug where exceptions escape middleware during multipart/streaming reads.
US30: APScheduler corre el cleanup diario a medianoche via lifespan.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

import structlog
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from supabase import acreate_client

from aura_interviewer.api.middleware.exception_handler import register_exception_handlers
from aura_interviewer.api.routers import admin, candidates, health, interview, jobs, profile
from aura_interviewer.infrastructure.background.cleanup_service import run_cleanup
from aura_interviewer.infrastructure.config import get_settings

logger = structlog.get_logger(__name__)


@asynccontextmanager
async def _lifespan(app: FastAPI):
    """Inicia el scheduler de limpieza diaria al arrancar. Lo detiene al cerrar."""
    settings = get_settings()
    scheduler = AsyncIOScheduler()

    async def _cleanup_job():
        client = await acreate_client(settings.supabase_url, settings.supabase_service_role_key)
        await run_cleanup(client)

    # AC30.1 — ejecuta diariamente a medianoche
    scheduler.add_job(_cleanup_job, CronTrigger(hour=0, minute=0))
    scheduler.start()
    logger.info("cleanup.scheduler.started")

    yield

    scheduler.shutdown(wait=False)
    logger.info("cleanup.scheduler.stopped")


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Aura Interviewer API",
        description="AI-powered technical interview orchestration backend",
        version="0.1.0",
        docs_url="/docs" if not settings.is_production else None,
        redoc_url="/redoc" if not settings.is_production else None,
        lifespan=_lifespan,
    )

    register_exception_handlers(app)

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health.router)
    app.include_router(profile.router, prefix="/api/v1")
    app.include_router(jobs.router, prefix="/api/v1")
    app.include_router(candidates.router, prefix="/api/v1")
    app.include_router(interview.router, prefix="/api/v1")
    app.include_router(admin.router, prefix="/api/v1")

    logger.info("app.ready", environment=settings.environment)
    return app
