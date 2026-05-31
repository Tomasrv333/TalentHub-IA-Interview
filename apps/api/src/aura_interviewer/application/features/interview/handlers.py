"""
Interview Use-Cases (US12, US13, US14, US17, US18, US19, US23, US24, US27)
01. InitSessionHandler.      Crea sesión (US14), analiza CV (US12), preguntas semilla (US13).
02. ProcessTurnHandler.      Transcribe (US17), historial (US18), LLM (US19), cierre (US23).
03. GenerateReportHandler.   Genera reporte de evaluación 0-100 con Gemini/Ollama (US24).
04. GetTranscriptHandler.    Retorna historial completo de mensajes de la sesión (US27).
"""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from uuid import UUID, uuid4

import structlog

from aura_interviewer.application.features.interview.dtos import (
    EvaluationReportResponse,
    GenerateReportRequest,
    InitSessionRequest,
    InitSessionResponse,
    MessageResponse,
    SeedQuestion,
    TurnResponse,
)
from aura_interviewer.core.entities.models import (
    EvaluationReport,
    InterviewMessage,
    InterviewSession,
    MessageRole,
    SessionStatus,
)
from aura_interviewer.core.exceptions import ExternalServiceException, NotFoundException, ValidationException
from aura_interviewer.core.interfaces.repositories.base import ICandidateRepository, IInterviewRepository
from aura_interviewer.core.interfaces.services.base import ILlmService, ITranscriptionService, LlmMessage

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

        # US12 — análisis con LLM (truncar CV a 3000 chars para no saturar el contexto)
        _MAX_CV_CHARS = 3000
        cv_excerpt = cv_text[:_MAX_CV_CHARS] + ("..." if len(cv_text) > _MAX_CV_CHARS else "")

        user_prompt = (
            f"CV DEL CANDIDATO:\n{cv_excerpt}\n\n"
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


_TURN_SYSTEM_PROMPT = """Eres un entrevistador técnico profesional. Estás conduciendo una entrevista de trabajo.

Tu tarea en cada turno es:
1. Evaluar brevemente la respuesta del candidato (internamente, no en voz alta).
2. Hacer la siguiente pregunta técnica de la lista o, si ya se agotaron, cerrar la entrevista con un mensaje amable.

REGLAS:
- Responde SOLO con la siguiente pregunta o el mensaje de cierre. Sin evaluaciones explícitas.
- Sé conversacional y profesional.
- Si el candidato evadió la pregunta, reformúlala de otra manera.
- No repitas preguntas ya hechas.
- Máximo 2-3 oraciones por turno."""

_FINISH_MESSAGE = (
    "Muchas gracias por tu tiempo y por compartir tu experiencia con nosotros. "
    "Hemos completado todas las preguntas. Nos pondremos en contacto contigo con los resultados. ¡Buena suerte!"
)


class ProcessTurnHandler:
    """
    [US17 + US18 + US19 + US23 — Turno de Entrevista]
    01. Valida sesión activa y que no exceda max_turns (US23).
    02. Transcribe el audio del candidato con Whisper (US17). AC17.1/<5s, AC17.2/vacío.
    03. Persiste el mensaje del candidato en el historial (US18). AC18.1/orden, AC18.2/inmediato.
    04. Si se alcanzó max_turns → cierra la sesión y retorna mensaje de despedida (US23).
    05. En caso contrario, envía el historial completo a Ollama y obtiene la siguiente pregunta (US19).
    06. Persiste la respuesta del agente y retorna TurnResponse.
    """

    def __init__(
        self,
        interview_repo: IInterviewRepository,
        llm_service: ILlmService,
        transcription_service: ITranscriptionService,
    ) -> None:
        self._repo = interview_repo
        self._llm = llm_service
        self._stt = transcription_service

    async def execute(
        self,
        session_id: UUID,
        audio_bytes: bytes,
        language: str,
    ) -> TurnResponse:
        session = await self._repo.get_session_by_id(session_id)
        if not session:
            raise NotFoundException(f"Sesión {session_id} no encontrada.")
        if session.status != SessionStatus.ACTIVE:
            raise ValidationException("La sesión no está activa.")

        # US17 — transcripción STT
        transcription = await self._stt.transcribe(audio_bytes, language)
        logger.info("turn.transcribed", session_id=str(session_id), chars=len(transcription))

        new_turn = session.turn_count + 1

        # US18 — persistir mensaje del candidato (AC18.1 orden cronológico, AC18.2 inmediato)
        await self._repo.add_message(
            InterviewMessage(
                id=uuid4(),
                session_id=session_id,
                role=MessageRole.USER,
                content=transcription,
                turn_number=new_turn,
                created_at=datetime.now(timezone.utc),
            )
        )

        # US23 — detectar fin de sesión
        if new_turn >= session.max_turns:
            updated = InterviewSession(
                id=session.id,
                candidate_id=session.candidate_id,
                status=SessionStatus.COMPLETED,
                turn_count=new_turn,
                max_turns=session.max_turns,
                started_at=session.started_at,
                completed_at=datetime.now(timezone.utc),
            )
            await self._repo.update_session(updated)

            await self._repo.add_message(
                InterviewMessage(
                    id=uuid4(),
                    session_id=session_id,
                    role=MessageRole.ASSISTANT,
                    content=_FINISH_MESSAGE,
                    turn_number=new_turn,
                    created_at=datetime.now(timezone.utc),
                )
            )
            logger.info("session.completed", session_id=str(session_id), turns=new_turn)
            return TurnResponse(
                session_id=session_id,
                turn_number=new_turn,
                transcription=transcription,
                assistant_reply=_FINISH_MESSAGE,
                is_finished=True,
                finish_message=_FINISH_MESSAGE,
            )

        # US19 — orquestar LLM con historial completo
        history = await self._repo.get_messages_by_session(session_id)
        messages = [LlmMessage(role="system", content=_TURN_SYSTEM_PROMPT)]
        for msg in history:
            if msg.role in (MessageRole.USER, MessageRole.ASSISTANT):
                messages.append(LlmMessage(role=msg.role.value, content=msg.content))

        # US28 — AC28.1: si el LLM falla tras todos los reintentos, marcar sesión como abandoned
        try:
            assistant_reply = await self._llm.chat(messages)
        except ExternalServiceException as exc:
            logger.error(
                "turn.llm_failed",
                session_id=str(session_id),
                turn=new_turn,
                error=str(exc),
            )
            await self._repo.update_session(
                InterviewSession(
                    id=session.id,
                    candidate_id=session.candidate_id,
                    status=SessionStatus.ABANDONED,
                    turn_count=new_turn,
                    max_turns=session.max_turns,
                    started_at=session.started_at,
                )
            )
            raise

        await self._repo.add_message(
            InterviewMessage(
                id=uuid4(),
                session_id=session_id,
                role=MessageRole.ASSISTANT,
                content=assistant_reply,
                turn_number=new_turn,
                created_at=datetime.now(timezone.utc),
            )
        )

        # Actualizar turno en sesión
        await self._repo.update_session(
            InterviewSession(
                id=session.id,
                candidate_id=session.candidate_id,
                status=SessionStatus.ACTIVE,
                turn_count=new_turn,
                max_turns=session.max_turns,
                started_at=session.started_at,
            )
        )

        logger.info("turn.completed", session_id=str(session_id), turn=new_turn)
        return TurnResponse(
            session_id=session_id,
            turn_number=new_turn,
            transcription=transcription,
            assistant_reply=assistant_reply,
            is_finished=False,
        )


_REPORT_SYSTEM_PROMPT = """Eres un evaluador técnico experto. Analiza la transcripción completa de una entrevista técnica
y genera un reporte de evaluación estructurado en JSON.

CRITERIOS DE EVALUACIÓN:
- Profundidad técnica de las respuestas
- Claridad y capacidad de comunicación
- Relevancia de la experiencia mencionada
- Capacidad de resolución de problemas

Responde ÚNICAMENTE con un objeto JSON válido:
{
  "score": <número entero 0-100>,
  "pros": "<fortalezas observadas, máx 3 puntos separados por punto y coma>",
  "cons": "<áreas de mejora, máx 3 puntos separados por punto y coma>",
  "verdict": "<recomendación final: Muy recomendado | Recomendado | Considerar | No recomendado>"
}"""


class GenerateReportHandler:
    """
    [US24 — Generación de Reporte de Evaluación]
    01. Recupera historial completo de la sesión.
    02. Envía toda la transcripción al LLM para análisis profundo.
    03. Parsea el JSON con score 0-100, pros, cons y veredicto (AC24.1).
    04. Persiste el reporte vinculado a la sesión (AC24.2).
    """

    def __init__(self, interview_repo: IInterviewRepository, llm_service: ILlmService) -> None:
        self._repo = interview_repo
        self._llm = llm_service

    async def execute(self, req: GenerateReportRequest) -> EvaluationReportResponse:
        session = await self._repo.get_session_by_id(req.session_id)
        if not session:
            raise NotFoundException(f"Sesión {req.session_id} no encontrada.")
        if session.status != SessionStatus.COMPLETED:
            raise ValidationException("Solo se puede generar reporte de sesiones completadas.")

        # Idempotencia: si ya existe un reporte, lo retorna sin llamar al LLM
        existing = await self._repo.get_report_by_session(req.session_id)
        if existing:
            logger.info("report.already_exists", session_id=str(req.session_id))
            return EvaluationReportResponse(
                id=existing.id,
                session_id=existing.session_id,
                score=existing.score,
                pros=existing.pros,
                cons=existing.cons,
                verdict=existing.verdict,
                generated_at=existing.generated_at.isoformat(),
            )

        messages_list = await self._repo.get_messages_by_session(req.session_id)

        # Construir transcripción legible para el LLM
        transcript_lines: list[str] = []
        for msg in messages_list:
            if msg.role == MessageRole.USER:
                transcript_lines.append(f"CANDIDATO: {msg.content}")
            elif msg.role == MessageRole.ASSISTANT:
                transcript_lines.append(f"ENTREVISTADOR: {msg.content}")
        transcript = "\n\n".join(transcript_lines)

        raw = await self._llm.chat([
            LlmMessage(role="system", content=_REPORT_SYSTEM_PROMPT),
            LlmMessage(role="user", content=f"TRANSCRIPCIÓN DE LA ENTREVISTA:\n\n{transcript}"),
        ])

        parsed = _parse_report_response(raw)

        report = EvaluationReport(
            id=uuid4(),
            session_id=req.session_id,
            score=parsed["score"],
            pros=parsed["pros"],
            cons=parsed["cons"],
            verdict=parsed["verdict"],
            raw_json=raw,
            generated_at=datetime.now(timezone.utc),
        )
        saved = await self._repo.save_report(report)
        logger.info("report.generated", session_id=str(req.session_id), score=saved.score)

        return EvaluationReportResponse(
            id=saved.id,
            session_id=saved.session_id,
            score=saved.score,
            pros=saved.pros,
            cons=saved.cons,
            verdict=saved.verdict,
            generated_at=saved.generated_at.isoformat(),
        )


class GetTranscriptHandler:
    """[US27 — Transcripción completa de la sesión]"""

    def __init__(self, interview_repo: IInterviewRepository) -> None:
        self._repo = interview_repo

    async def execute(self, session_id: UUID) -> list[MessageResponse]:
        session = await self._repo.get_session_by_id(session_id)
        if not session:
            raise NotFoundException(f"Sesión {session_id} no encontrada.")

        messages_list = await self._repo.get_messages_by_session(session_id)
        return [
            MessageResponse(
                id=m.id,
                role=m.role.value,
                content=m.content,
                turn_number=m.turn_number,
                created_at=m.created_at.isoformat(),
            )
            for m in messages_list
            if m.role in (MessageRole.USER, MessageRole.ASSISTANT)
        ]


def _parse_report_response(raw: str) -> dict:
    match = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, re.DOTALL)
    json_str = match.group(1) if match else raw.strip()
    brace = re.search(r"\{.*\}", json_str, re.DOTALL)
    if brace:
        json_str = brace.group(0)

    try:
        data = json.loads(json_str)
    except json.JSONDecodeError as exc:
        raise ValidationException("El LLM no retornó un JSON válido para el reporte.") from exc

    for field in ("score", "pros", "cons", "verdict"):
        if field not in data:
            raise ValidationException(f"Campo requerido ausente en reporte: {field}")

    score = int(data["score"])
    if not 0 <= score <= 100:
        raise ValidationException("El score debe estar entre 0 y 100.")

    data["score"] = score
    return data
