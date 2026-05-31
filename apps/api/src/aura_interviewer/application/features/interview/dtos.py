"""DTOs for the interview feature (US12-US23)."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel


class InitSessionRequest(BaseModel):
    candidate_id: UUID


class SeedQuestion(BaseModel):
    index: int       # 1-3
    question: str


class InitSessionResponse(BaseModel):
    """
    Retornada al frontend tras US12+US13+US14.
    Contiene el session_id y las 3 preguntas semilla generadas por el LLM.
    """
    session_id: UUID
    opening_message: str
    questions: list[SeedQuestion]


class GenerateReportRequest(BaseModel):
    session_id: UUID


class EvaluationReportResponse(BaseModel):
    """US24 — reporte completo de evaluación."""
    id: UUID
    session_id: UUID
    score: int
    pros: str
    cons: str
    verdict: str
    generated_at: str


class MessageResponse(BaseModel):
    """US27 — un mensaje del historial de la entrevista."""
    id: UUID
    role: str
    content: str
    turn_number: int
    created_at: str


class TurnResponse(BaseModel):
    """Retornada tras procesar un turno de entrevista (US19)."""
    session_id: UUID
    turn_number: int
    transcription: str        # Texto del candidato (US17)
    assistant_reply: str      # Siguiente pregunta o mensaje del agente (US19)
    is_finished: bool         # True cuando se alcanzó max_turns (US23)
    finish_message: str | None = None  # Mensaje de despedida si is_finished=True
