"""
Storage Service
01. File Upload. Uploads binary content to a Supabase Storage bucket and returns the public URL.
02. File Deletion. Removes a file from the specified bucket by path.
"""

from __future__ import annotations

import structlog
from supabase import AsyncClient

from aura_interviewer.core.exceptions import ExternalServiceException
from aura_interviewer.core.interfaces.services.base import IStorageService

logger = structlog.get_logger(__name__)


class SupabaseStorageService(IStorageService):
    def __init__(self, client: AsyncClient) -> None:
        self._client = client

    async def upload(self, content: bytes, bucket: str, path: str, content_type: str) -> str:
        try:
            await self._client.storage.from_(bucket).upload(
                path=path,
                file=content,
                file_options={"content-type": content_type, "upsert": "true"},
            )
            public_url = await self._client.storage.from_(bucket).get_public_url(path)
            logger.info("storage.upload.done", bucket=bucket, path=path)
            return public_url
        except Exception as exc:
            logger.error("storage.upload.error", bucket=bucket, path=path, error=str(exc))
            raise ExternalServiceException("Supabase Storage", str(exc)) from exc

    async def delete(self, bucket: str, path: str) -> None:
        try:
            await self._client.storage.from_(bucket).remove([path])
            logger.info("storage.delete.done", bucket=bucket, path=path)
        except Exception as exc:
            logger.error("storage.delete.error", bucket=bucket, path=path, error=str(exc))
            raise ExternalServiceException("Supabase Storage", str(exc)) from exc
