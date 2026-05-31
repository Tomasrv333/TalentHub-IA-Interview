"""Unit Tests — run_cleanup (US30)."""

from __future__ import annotations

from unittest.mock import AsyncMock, MagicMock
import pytest

from aura_interviewer.infrastructure.background.cleanup_service import run_cleanup, _get_cutoff_iso


class TestCleanupService:
    async def test_deletes_abandoned_sessions_and_returns_count(self):
        """AC30.1 — elimina sesiones pending/abandoned de más de 24h."""
        # table() es síncrono — usar MagicMock, no AsyncMock
        client = MagicMock()
        mock_chain = (
            client.table.return_value
            .delete.return_value
            .in_.return_value
            .lt.return_value
        )
        mock_chain.execute = AsyncMock(return_value=MagicMock(data=[{"id": "1"}, {"id": "2"}]))

        deleted = await run_cleanup(client)

        assert deleted == 2
        client.table.assert_called_with("interview_sessions")
        mock_chain.execute.assert_awaited_once()

    async def test_returns_zero_on_exception(self):
        """AC30.2 — error en DB no rompe el proceso, retorna 0."""
        client = AsyncMock()
        client.table.side_effect = Exception("DB error")

        deleted = await run_cleanup(client)
        assert deleted == 0

    def test_cutoff_is_24h_ago(self):
        """La fecha de corte debe ser hace 24 horas."""
        from datetime import datetime, timezone
        cutoff_str = _get_cutoff_iso()
        cutoff = datetime.fromisoformat(cutoff_str)
        now = datetime.now(timezone.utc)
        diff_hours = (now - cutoff).total_seconds() / 3600
        assert 23.9 < diff_hours < 24.1
