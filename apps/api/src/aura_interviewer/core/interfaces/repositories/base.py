"""Repository interfaces — contracts only, no implementation details."""

from __future__ import annotations

from abc import ABC, abstractmethod
from uuid import UUID

from aura_interviewer.core.entities.models import (
    Candidate,
    EvaluationReport,
    InterviewMessage,
    InterviewSession,
    JobPosting,
    Recruiter,
)


class IJobPostingRepository(ABC):
    @abstractmethod
    async def get_by_id(self, job_id: UUID) -> JobPosting | None: ...

    @abstractmethod
    async def get_by_recruiter(self, recruiter_id: UUID) -> list[JobPosting]: ...

    @abstractmethod
    async def create(self, job: JobPosting) -> JobPosting: ...

    @abstractmethod
    async def update(self, job: JobPosting) -> JobPosting: ...


class ICandidateRepository(ABC):
    @abstractmethod
    async def get_by_id(self, candidate_id: UUID) -> Candidate | None: ...

    @abstractmethod
    async def exists_by_email_and_job(self, email: str, job_posting_id: UUID) -> bool: ...

    @abstractmethod
    async def get_by_job(self, job_posting_id: UUID) -> list[Candidate]: ...

    @abstractmethod
    async def create(self, candidate: Candidate) -> Candidate: ...


class IInterviewRepository(ABC):
    @abstractmethod
    async def get_session_by_id(self, session_id: UUID) -> InterviewSession | None: ...

    @abstractmethod
    async def create_session(self, session: InterviewSession) -> InterviewSession: ...

    @abstractmethod
    async def update_session(self, session: InterviewSession) -> InterviewSession: ...

    @abstractmethod
    async def add_message(self, message: InterviewMessage) -> InterviewMessage: ...

    @abstractmethod
    async def get_messages_by_session(self, session_id: UUID) -> list[InterviewMessage]: ...

    @abstractmethod
    async def save_report(self, report: EvaluationReport) -> EvaluationReport: ...

    @abstractmethod
    async def get_sessions_by_candidate(self, candidate_id: UUID) -> list[InterviewSession]: ...

    @abstractmethod
    async def get_report_by_session(self, session_id: UUID) -> EvaluationReport | None: ...


class IRecruiterRepository(ABC):
    @abstractmethod
    async def get_by_id(self, recruiter_id: UUID) -> Recruiter | None: ...

    @abstractmethod
    async def upsert(self, recruiter: Recruiter) -> Recruiter: ...
