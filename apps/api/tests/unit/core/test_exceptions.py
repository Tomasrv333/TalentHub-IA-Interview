"""Unit tests — core domain exceptions."""

from __future__ import annotations

import pytest

from aura_interviewer.core.exceptions import (
    ConflictException,
    DomainException,
    ExternalServiceException,
    ForbiddenException,
    NotFoundException,
    UnauthorizedException,
    ValidationException,
)


def test_external_service_exception_formats_message():
    exc = ExternalServiceException("Supabase", "connection refused")
    assert "[Supabase] connection refused" in str(exc)
    assert exc.service == "Supabase"


def test_external_service_exception_is_domain_exception():
    exc = ExternalServiceException("Ollama", "timeout")
    assert isinstance(exc, DomainException)


def test_all_exceptions_are_domain_exceptions():
    for cls in (NotFoundException, ConflictException, ValidationException,
                ForbiddenException, UnauthorizedException):
        exc = cls("test message")
        assert isinstance(exc, DomainException)
        assert str(exc) == "test message"
