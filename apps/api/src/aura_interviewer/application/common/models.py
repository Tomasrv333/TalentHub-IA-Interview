"""Standard API response envelope — all endpoints return this shape."""

from __future__ import annotations

from typing import Any, Generic, TypeVar

from pydantic import BaseModel

T = TypeVar("T")


class ResponseMeta(BaseModel):
    request_id: str


class ApiResponse(BaseModel, Generic[T]):
    data: T | None = None
    errors: list[str] | None = None
    meta: ResponseMeta | None = None

    @classmethod
    def ok(cls, data: Any, request_id: str | None = None) -> "ApiResponse":
        import uuid
        return cls(
            data=data,
            meta=ResponseMeta(request_id=request_id or str(uuid.uuid4())[:12]),
        )

    @classmethod
    def fail(cls, error: str | list[str]) -> "ApiResponse":
        errors = [error] if isinstance(error, str) else error
        return cls(errors=errors)
