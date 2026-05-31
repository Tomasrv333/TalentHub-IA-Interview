"""
Global Error Handling
01. Exception Mapping. Registers FastAPI exception handlers (not BaseHTTPMiddleware)
    to avoid the known Starlette bug where exceptions escape middleware during
    multipart/streaming request body reads.
"""

from __future__ import annotations

import structlog
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from aura_interviewer.application.common.models import ApiResponse
from aura_interviewer.core.exceptions import (
    ConflictException,
    DomainException,
    ExternalServiceException,
    ForbiddenException,
    NotFoundException,
    UnauthorizedException,
    ValidationException,
)

logger = structlog.get_logger(__name__)

_STATUS_MAP: dict[type[DomainException], int] = {
    NotFoundException: 404,
    ConflictException: 409,
    ValidationException: 400,
    ForbiddenException: 403,
    UnauthorizedException: 401,
    ExternalServiceException: 502,
}


async def _domain_exception_handler(request: Request, exc: DomainException) -> JSONResponse:
    status = _STATUS_MAP.get(type(exc), 400)
    logger.warning("domain.exception", type=type(exc).__name__, detail=str(exc))
    return JSONResponse(
        status_code=status,
        content=ApiResponse.fail(str(exc)).model_dump(),
    )


async def _unhandled_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    logger.error("unhandled.exception", error=str(exc), exc_info=True)
    return JSONResponse(
        status_code=500,
        content=ApiResponse.fail("Ocurrió un error interno. Inténtalo de nuevo.").model_dump(),
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Registra los handlers de excepción directamente en la app de FastAPI."""
    app.add_exception_handler(DomainException, _domain_exception_handler)
    for exc_class in _STATUS_MAP:
        app.add_exception_handler(exc_class, _domain_exception_handler)
    app.add_exception_handler(Exception, _unhandled_exception_handler)
