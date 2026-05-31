"""Service interfaces — abstractions for external AI/storage services."""

from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass


@dataclass(frozen=True)
class LlmMessage:
    role: str  # "system" | "user" | "assistant"
    content: str


class ILlmService(ABC):
    @abstractmethod
    async def chat(self, messages: list[LlmMessage]) -> str:
        """Send conversation history to Ollama and return the assistant reply."""
        ...


class ITranscriptionService(ABC):
    @abstractmethod
    async def transcribe(self, audio_bytes: bytes, language: str) -> str:
        """Transcribe audio bytes to text using Whisper."""
        ...


class IStorageService(ABC):
    @abstractmethod
    async def upload(
        self, content: bytes, bucket: str, path: str, content_type: str
    ) -> str:
        """Upload a file and return its public URL."""
        ...

    @abstractmethod
    async def delete(self, bucket: str, path: str) -> None: ...


class IInterviewOrchestrator(ABC):
    @abstractmethod
    async def initialize_session(self, candidate_id: str, job_id: str) -> dict: ...

    @abstractmethod
    async def process_turn(self, session_id: str, transcribed_text: str) -> dict: ...

    @abstractmethod
    async def generate_report(self, session_id: str) -> dict: ...
