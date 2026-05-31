"""
Interview Repository — Supabase Implementation (US14+)
01. get_session_by_id.      Fetches a session by UUID.
02. create_session.         Inserts a new interview session.
03. update_session.         Updates status, turn_count, completed_at.
04. add_message.            Inserts a message into the session history.
05. get_messages_by_session. Returns all messages ordered by turn_number.
06. save_report.            Persists the evaluation report (US24).
"""

from __future__ import annotations

from datetime import datetime
from uuid import UUID

import structlog
from supabase import AsyncClient

from aura_interviewer.core.entities.models import (
    EvaluationReport,
    InterviewMessage,
    InterviewSession,
    MessageRole,
    SessionStatus,
)
from aura_interviewer.core.exceptions import ExternalServiceException
from aura_interviewer.core.interfaces.repositories.base import IInterviewRepository

logger = structlog.get_logger(__name__)

_SESSIONS = "interview_sessions"
_MESSAGES = "interview_messages"
_REPORTS  = "evaluation_reports"


class SupabaseInterviewRepository(IInterviewRepository):
    def __init__(self, client: AsyncClient) -> None:
        self._client = client

    async def get_session_by_id(self, session_id: UUID) -> InterviewSession | None:
        try:
            res = (
                await self._client.table(_SESSIONS)
                .select("*")
                .eq("id", str(session_id))
                .maybe_single()
                .execute()
            )
            return self._row_to_session(res.data) if res and res.data else None
        except Exception as exc:
            logger.error("interview_repo.get_session.error", id=str(session_id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def create_session(self, session: InterviewSession) -> InterviewSession:
        payload = {
            "id": str(session.id),
            "candidate_id": str(session.candidate_id),
            "status": session.status.value,
            "turn_count": session.turn_count,
            "max_turns": session.max_turns,
        }
        try:
            res = await self._client.table(_SESSIONS).insert(payload).execute()
            return self._row_to_session(res.data[0])
        except Exception as exc:
            logger.error("interview_repo.create_session.error", error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def update_session(self, session: InterviewSession) -> InterviewSession:
        payload: dict = {
            "status": session.status.value,
            "turn_count": session.turn_count,
        }
        if session.completed_at:
            payload["completed_at"] = session.completed_at.isoformat()
        try:
            res = (
                await self._client.table(_SESSIONS)
                .update(payload)
                .eq("id", str(session.id))
                .execute()
            )
            return self._row_to_session(res.data[0])
        except Exception as exc:
            logger.error("interview_repo.update_session.error", id=str(session.id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def add_message(self, message: InterviewMessage) -> InterviewMessage:
        payload = {
            "id": str(message.id),
            "session_id": str(message.session_id),
            "role": message.role.value,
            "content": message.content,
            "turn_number": message.turn_number,
        }
        try:
            res = await self._client.table(_MESSAGES).insert(payload).execute()
            return self._row_to_message(res.data[0])
        except Exception as exc:
            logger.error("interview_repo.add_message.error", error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def get_messages_by_session(self, session_id: UUID) -> list[InterviewMessage]:
        try:
            res = (
                await self._client.table(_MESSAGES)
                .select("*")
                .eq("session_id", str(session_id))
                .order("turn_number", desc=False)
                .execute()
            )
            return [self._row_to_message(r) for r in (res.data or [])]
        except Exception as exc:
            logger.error("interview_repo.get_messages.error", session_id=str(session_id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def get_sessions_by_candidate(self, candidate_id: UUID) -> list[InterviewSession]:
        try:
            res = (
                await self._client.table(_SESSIONS)
                .select("*")
                .eq("candidate_id", str(candidate_id))
                .order("started_at", desc=True)
                .execute()
            )
            return [self._row_to_session(r) for r in (res.data or [])]
        except Exception as exc:
            logger.error("interview_repo.get_sessions_by_candidate.error", candidate_id=str(candidate_id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def get_report_by_session(self, session_id: UUID) -> EvaluationReport | None:
        try:
            res = (
                await self._client.table(_REPORTS)
                .select("*")
                .eq("session_id", str(session_id))
                .maybe_single()
                .execute()
            )
            if not res or not res.data:
                return None
            row = res.data
            return EvaluationReport(
                id=UUID(row["id"]),
                session_id=UUID(row["session_id"]),
                score=row["score"],
                pros=row["pros"],
                cons=row["cons"],
                verdict=row["verdict"],
                raw_json=row["raw_json"],
                generated_at=datetime.fromisoformat(row["generated_at"]),
            )
        except Exception as exc:
            logger.error("interview_repo.get_report.error", session_id=str(session_id), error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    async def save_report(self, report: EvaluationReport) -> EvaluationReport:
        payload = {
            "id": str(report.id),
            "session_id": str(report.session_id),
            "score": report.score,
            "pros": report.pros,
            "cons": report.cons,
            "verdict": report.verdict,
            "raw_json": report.raw_json,
        }
        try:
            res = await self._client.table(_REPORTS).insert(payload).execute()
            row = res.data[0]
            return EvaluationReport(
                id=UUID(row["id"]),
                session_id=UUID(row["session_id"]),
                score=row["score"],
                pros=row["pros"],
                cons=row["cons"],
                verdict=row["verdict"],
                raw_json=row["raw_json"],
                generated_at=datetime.fromisoformat(row["generated_at"]),
            )
        except Exception as exc:
            logger.error("interview_repo.save_report.error", error=str(exc))
            raise ExternalServiceException("Supabase DB", str(exc)) from exc

    @staticmethod
    def _row_to_session(row: dict) -> InterviewSession:
        return InterviewSession(
            id=UUID(row["id"]),
            candidate_id=UUID(row["candidate_id"]),
            status=SessionStatus(row["status"]),
            turn_count=row["turn_count"],
            max_turns=row["max_turns"],
            started_at=datetime.fromisoformat(row["started_at"]),
            completed_at=datetime.fromisoformat(row["completed_at"]) if row.get("completed_at") else None,
        )

    @staticmethod
    def _row_to_message(row: dict) -> InterviewMessage:
        return InterviewMessage(
            id=UUID(row["id"]),
            session_id=UUID(row["session_id"]),
            role=MessageRole(row["role"]),
            content=row["content"],
            turn_number=row["turn_number"],
            created_at=datetime.fromisoformat(row["created_at"]),
        )
