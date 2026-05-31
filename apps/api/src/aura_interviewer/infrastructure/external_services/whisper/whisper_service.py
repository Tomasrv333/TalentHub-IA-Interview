"""
STT Service
01. Audio Transcription. Loads the faster-whisper model once (singleton) and transcribes
    audio bytes in-process. Returns plain text. Raises ValidationException if no speech detected.
"""

from __future__ import annotations

import asyncio
import io
import threading

import structlog
from faster_whisper import WhisperModel

from aura_interviewer.core.exceptions import ExternalServiceException, ValidationException
from aura_interviewer.core.interfaces.services.base import ITranscriptionService
from aura_interviewer.infrastructure.config import Settings

logger = structlog.get_logger(__name__)


class WhisperTranscriptionService(ITranscriptionService):
    """
    Whisper model is loaded lazily on first use and kept in memory for the lifetime of the process.
    Thread-safe initialization via a lock — concurrent requests don't double-load the model.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self._model: WhisperModel | None = None
        self._lock = threading.Lock()

    def _ensure_model(self) -> WhisperModel:
        if self._model is None:
            with self._lock:
                if self._model is None:
                    logger.info(
                        "whisper.model.loading",
                        size=self._settings.whisper_model_size,
                        device=self._settings.whisper_device,
                    )
                    self._model = WhisperModel(
                        self._settings.whisper_model_size,
                        device=self._settings.whisper_device,
                        compute_type="int8",
                    )
                    logger.info("whisper.model.ready")
        return self._model

    async def transcribe(self, audio_bytes: bytes, language: str) -> str:
        model = self._ensure_model()

        # Run blocking transcription in thread pool to avoid blocking the event loop
        loop = asyncio.get_event_loop()
        try:
            result = await loop.run_in_executor(
                None,
                lambda: self._transcribe_sync(model, audio_bytes, language),
            )
        except Exception as exc:
            logger.error("whisper.transcription.error", error=str(exc))
            raise ExternalServiceException("Whisper", str(exc)) from exc

        if not result.strip():
            raise ValidationException("No se detectó audio en la grabación.")

        logger.info("whisper.transcription.done", chars=len(result), language=language)
        return result

    def _transcribe_sync(self, model: WhisperModel, audio_bytes: bytes, language: str) -> str:
        segments, _ = model.transcribe(
            io.BytesIO(audio_bytes),
            language=language,
            beam_size=5,
        )
        return " ".join(seg.text for seg in segments).strip()
