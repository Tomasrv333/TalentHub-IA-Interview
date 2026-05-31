"""
Interview Use-Cases (US12, US13, US14)
01. InitSessionHandler. Crea la sesión (US14), analiza el CV con Ollama (US12),
    genera 3 preguntas técnicas personalizadas (US13) y persiste el primer mensaje.
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from uuid import UUID, uuid4

import structlog

from aura_interviewer.application.features.interview.dtos import (
    InitSessionRequest,
    InitSessionResponse,
    SeedQuestion,
)
from aura_interviewer.core.entities.models import (
    InterviewMessage,
    InterviewSession,
    MessageRole,
    SessionStatus,
)
from aura_interviewer.core.exceptions import ExternalServiceException, NotFoundException, ValidationException
from aura_interviewer.core.interfaces.repositories.base import ICandidateRepository, IInterviewRepository
from aura_interviewer.core.interfaces.services.base import ILlmService, LlmMessage

logger = structlog.get_logger(__name__)

_SYSTEM_PROMPT = """Eres un entrevistador técnico experto y profesional.
Tu tarea es analizar el CV de un candidato y la descripción de la vacante,
y generar exactamente 3 preguntas técnicas personalizadas y específicas.

REGLAS ESTRICTAS:
- Las preguntas DEBEN referenciar tecnologías o experiencias concretas del CV.
- NO generes preguntas genéricas como "¿Cuál es tu fortaleza?".
- Responde ÚNICAMENTE con un objeto JSON válido, sin texto adicional.
- Formato requerido:
{
  "opening": "Mensaje de bienvenida breve y profesional (1-2 oraciones)",
  "questions": [
    {"index": 1, "question": "Pregunta técnica específica 1"},
    {"index": 2, "question": "Pregunta técnica específica 2"},
    {"index": 3, "question": "Pregunta técnica específica 3"}
  ]
}"""


class InitSessionHandler:
    """
    [US12 + US13 + US14 — Inicialización de Sesión con Análisis LLM]
    01. Busca el candidato y valida que tenga CV.
    02. Crea la InterviewSession en BD con status=active (US14).
    03. Envía CV + vacante a Ollama con timeout 30s (US12).
    04. Parsea el JSON de respuesta con 3 preguntas (US13).
    05. Persiste el mensaje de sistema con las preguntas.
    06. Retorna session_id + opening + questions al frontend.
    """

    def __init__(
        self,
        candidate_repo: ICandidateRepository,
        interview_repo: IInterviewRepository,
        llm_service: ILlmService,
    ) -> None:
        self._candidate_repo = candidate_repo
        self._interview_repo = interview_repo
        self._llm = llm_service

    async def execute(self, req: InitSessionRequest) -> InitSessionResponse:
        candidate = await self._candidate_repo.get_by_id(req.candidate_id)
        if not candidate:
            raise NotFoundException(f"Candidato {req.candidate_id} no encontrado.")

        cv_text = candidate.cv_text or ""
        if not cv_text.strip():
            raise ValidationException("El CV del candidato no tiene texto extraíble.")

        # US14 — crear sesión
        now = datetime.now(timezone.utc)
        session = await self._interview_repo.create_session(
            InterviewSession(
                id=uuid4(),
                candidate_id=candidate.id,
                status=SessionStatus.ACTIVE,
                turn_count=0,
                max_turns=5,
                started_at=now,
            )
        )
        logger.info("session.created", session_id=str(session.id), candidate_id=str(candidate.id))

        # US12 — análisis con LLM
        user_prompt = (
            f"CV DEL CANDIDATO:\n{cv_text}\n\n"
            f"NOMBRE DEL CANDIDATO: {candidate.full_name}\n\n"
            "Basándote en este CV, genera el JSON con las 3 preguntas técnicas."
        )

        try:
            raw = await self._llm.chat([
                LlmMessage(role="system", content=_SYSTEM_PROMPT),
                LlmMessage(role="user", content=user_prompt),
            ])
        except ExternalServiceException:
            # Marcar sesión como abandonada si el LLM falla
            await self._interview_repo.update_session(
                InterviewSession(
                    id=session.id,
                    candidate_id=session.candidate_id,
                    status=SessionStatus.ABANDONED,
                    turn_count=0,
                    max_turns=session.max_turns,
                    started_at=session.started_at,
                )
            )
            raise

        # US13 — parsear JSON con validación
        parsed = _parse_llm_response(raw)

        # Persistir mensaje de sistema con las preguntas generadas
        await self._interview_repo.add_message(
            InterviewMessage(
                id=uuid4(),
                session_id=session.id,
                role=MessageRole.SYSTEM,
                content=raw,
                turn_number=0,
                created_at=now,
            )
        )

        logger.info("session.initialized", session_id=str(session.id), questions=len(parsed["questions"]))
        return InitSessionResponse(
            session_id=session.id,
            opening_message=parsed["opening"],
            questions=[SeedQuestion(**q) for q in parsed["questions"]],
        )


def _parse_llm_response(raw: str) -> dict:
    """
    Extrae y valida el JSON de la respuesta del LLM.
    Maneja casos donde el modelo envuelve el JSON en bloques ```json ... ```.
    Lanza ValidationException si la estructura no es válida.
    """
    # Extrae bloque JSON si viene envuelto en markdown
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.DOTALL)
    json_str = match.group(1) if match else raw.strip()

    # Intenta encontrar el objeto JSON directamente
    brace_match = re.search(r"\{.*\}", json_str, re.DOTALL)
    if brace_match:
        json_str = brace_match.group(0)

    try:
        data = json.loads(json_str)
    except json.JSONDecodeError as exc:
        logger.error("llm.parse_error", raw=raw[:200], error=str(exc))
        raise ValidationException("El LLM no retornó un JSON válido.") from exc

    if "opening" not in data or "questions" not in data:
        raise ValidationException("El JSON del LLM no tiene los campos requeridos.")

    questions = data["questions"]
    if not isinstance(questions, list) or len(questions) != 3:
        raise ValidationException("El LLM debe generar exactamente 3 preguntas.")

    for q in questions:
        if "index" not in q or "question" not in q:
            raise ValidationException("Formato de pregunta inválido en respuesta del LLM.")

    return data
