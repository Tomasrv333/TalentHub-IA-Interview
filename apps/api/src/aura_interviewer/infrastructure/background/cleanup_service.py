"""
Cleanup Background Service (US30)
01. Ejecución diaria a medianoche (AC30.1).
02. Elimina en cascada sesiones con status pending/abandoned de más de 24h (AC30.2).
03. No afecta sesiones completadas.
"""

from __future__ import annotations

import structlog
from supabase import AsyncClient

logger = structlog.get_logger(__name__)

_CLEANUP_SQL = """
DELETE FROM interview_sessions
WHERE status IN ('pending', 'abandoned')
  AND started_at < NOW() - INTERVAL '24 hours'
"""


async def run_cleanup(client: AsyncClient) -> int:
    """
    Elimina sesiones huérfanas de más de 24 horas.
    Retorna el número de filas eliminadas.
    AC30.2: solo afecta pending y abandoned, nunca completed.
    """
    try:
        res = (
            await client.table("interview_sessions")
            .delete()
            .in_("status", ["pending", "abandoned"])
            .lt("started_at", _get_cutoff_iso())
            .execute()
        )
        deleted = len(res.data or [])
        logger.info("cleanup.done", deleted=deleted)
        return deleted
    except Exception as exc:
        logger.error("cleanup.error", error=str(exc))
        return 0


def _get_cutoff_iso() -> str:
    from datetime import datetime, timedelta, timezone
    cutoff = datetime.now(timezone.utc) - timedelta(hours=24)
    return cutoff.isoformat()
