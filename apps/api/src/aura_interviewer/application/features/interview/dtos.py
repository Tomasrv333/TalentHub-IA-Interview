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
