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


class TurnResponse(BaseModel):
    """Retornada tras procesar un turno de entrevista (US19)."""
    session_id: UUID
    turn_number: int
    transcription: str        # Texto del candidato (US17)
    assistant_reply: str      # Siguiente pregunta o mensaje del agente (US19)
    is_finished: bool         # True cuando se alcanzó max_turns (US23)
    finish_message: str | None = None  # Mensaje de despedida si is_finished=True
