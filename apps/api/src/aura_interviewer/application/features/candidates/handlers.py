"""
Candidates Use-Cases (US09 + US10)
01. UploadCvHandler. Valida job activo, extrae texto del PDF y sube a Storage.
02. CreateCandidateHandler. Valida unicidad de email por vacante y persiste el candidato.
"""

from __future__ import annotations

from datetime import datetime, timezone
from uuid import UUID, uuid4

import structlog

from aura_interviewer.application.features.candidates.dtos import (
    CandidateResponse,
    CandidateWithScoreResponse,
    CreateCandidateRequest,
    CvUploadResponse,
)
from aura_interviewer.core.entities.models import Candidate, JobStatus
from aura_interviewer.core.exceptions import ConflictException, ValidationException
from aura_interviewer.core.interfaces.repositories.base import ICandidateRepository, IInterviewRepository, IJobPostingRepository
from aura_interviewer.core.interfaces.services.base import IStorageService
from aura_interviewer.infrastructure.external_services.pdf.pdf_extractor import PdfExtractorService

logger = structlog.get_logger(__name__)

_CV_BUCKET = "cvs"


class UploadCvHandler:
    """
    [US09 — Extracción de Texto de CV]
    01. Verifica que la vacante existe y está activa.
    02. Extrae texto plano del PDF usando PdfExtractorService.
    03. Sube el PDF a Supabase Storage en cvs/{job_id}/{uuid}.pdf.
    04. Retorna cv_url y cv_text para ser usados en US10.
    """

    def __init__(
        self,
        job_repo: IJobPostingRepository,
        pdf_service: PdfExtractorService,
        storage_service: IStorageService,
    ) -> None:
        self._job_repo = job_repo
        self._pdf_service = pdf_service
        self._storage_service = storage_service

    async def execute(self, job_id: UUID, file_bytes: bytes, filename: str) -> CvUploadResponse:
        job = await self._job_repo.get_by_id(job_id)
        if not job:
            raise ValidationException(f"Vacante {job_id} no encontrada.")
        if job.status != JobStatus.ACTIVE:
            raise ValidationException("No se puede aplicar a una vacante cerrada.")

        cv_text = self._pdf_service.extract_text(file_bytes)

        file_id = uuid4()
        storage_path = f"{job_id}/{file_id}.pdf"
        cv_url = await self._storage_service.upload(
            bucket=_CV_BUCKET,
            path=storage_path,
            content=file_bytes,
            content_type="application/pdf",
        )

        logger.info("cv.uploaded", job_id=str(job_id), path=storage_path)
        return CvUploadResponse(cv_url=cv_url, cv_text=cv_text)


class CreateCandidateHandler:
    """
    [US10 — Ingreso de Datos Básicos]
    01. Valida nombre y email no vacíos.
    02. Verifica unicidad de email por vacante (AC10.1).
    03. Persiste el candidato y retorna CandidateResponse.
    """

    def __init__(self, repo: ICandidateRepository) -> None:
        self._repo = repo

    async def execute(self, req: CreateCandidateRequest) -> CandidateResponse:
        if not req.full_name.strip():
            raise ValidationException("El nombre es obligatorio.")
        if not req.email.strip():
            raise ValidationException("El email es obligatorio.")

        already_applied = await self._repo.exists_by_email_and_job(
            req.email.strip().lower(), req.job_posting_id
        )
        if already_applied:
            raise ConflictException("Ya aplicaste a esta vacante con ese email.")

        candidate = Candidate(
            id=uuid4(),
            job_posting_id=req.job_posting_id,
            full_name=req.full_name.strip(),
            email=req.email.strip().lower(),
            cv_url=req.cv_url,
            cv_text=req.cv_text,
            applied_at=datetime.now(timezone.utc),
        )
        saved = await self._repo.create(candidate)
        logger.info("candidate.created", candidate_id=str(saved.id), job_id=str(req.job_posting_id))
        return _to_response(saved)


class ListCandidatesWithScoreHandler:
    """
    [US25 — Listado de Candidatos con Score]
    01. Obtiene todos los candidatos de una vacante.
    02. Para cada candidato busca su sesión completada y el reporte asociado.
    03. Retorna lista ordenada por score descendente (AC25.1).
    """

    def __init__(self, candidate_repo: ICandidateRepository, interview_repo: IInterviewRepository) -> None:
        self._candidate_repo = candidate_repo
        self._interview_repo = interview_repo

    async def execute(self, job_posting_id: UUID) -> list[CandidateWithScoreResponse]:
        candidates = await self._candidate_repo.get_by_job(job_posting_id)
        result: list[CandidateWithScoreResponse] = []

        for candidate in candidates:
            sessions = await self._interview_repo.get_sessions_by_candidate(candidate.id)
            completed = next((s for s in sessions if s.status.value == "completed"), None)

            score: int | None = None
            verdict: str | None = None
            session_id = completed.id if completed else None

            if completed:
                report = await self._interview_repo.get_report_by_session(completed.id)
                if report:
                    score = report.score
                    verdict = report.verdict

            result.append(CandidateWithScoreResponse(
                id=candidate.id,
                full_name=candidate.full_name,
                email=candidate.email,
                applied_at=candidate.applied_at,
                score=score,
                verdict=verdict,
                session_id=session_id,
            ))

        # AC25.1 — ordenar por score descendente (sin score al final)
        result.sort(key=lambda c: c.score if c.score is not None else -1, reverse=True)
        return result


def _to_response(c: Candidate) -> CandidateResponse:
    return CandidateResponse(
        id=c.id,
        job_posting_id=c.job_posting_id,
        full_name=c.full_name,
        email=c.email,
        cv_url=c.cv_url,
        applied_at=c.applied_at,
    )
