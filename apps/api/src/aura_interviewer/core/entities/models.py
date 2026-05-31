"""Domain entities — pure Python dataclasses, zero external dependencies."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import StrEnum
from uuid import UUID


class SessionStatus(StrEnum):
    PENDING = "pending"
    ACTIVE = "active"
    COMPLETED = "completed"
    ABANDONED = "abandoned"


class MessageRole(StrEnum):
    SYSTEM = "system"
    ASSISTANT = "assistant"
    USER = "user"


class JobStatus(StrEnum):
    ACTIVE = "active"
    CLOSED = "closed"
    ARCHIVED = "archived"


class InterviewLanguage(StrEnum):
    SPANISH = "es"
    ENGLISH = "en"


@dataclass
class Recruiter:
    id: UUID
    email: str
    company_name: str
    logo_url: str | None
    created_at: datetime
    updated_at: datetime


@dataclass
class JobPosting:
    id: UUID
    recruiter_id: UUID
    title: str
    description: str
    tech_stack: str
    language: InterviewLanguage
    status: JobStatus
    created_at: datetime
    updated_at: datetime


@dataclass
class Candidate:
    id: UUID
    job_posting_id: UUID
    full_name: str
    email: str
    cv_url: str | None
    cv_text: str | None
    applied_at: datetime


@dataclass
class InterviewSession:
    id: UUID
    candidate_id: UUID
    status: SessionStatus
    turn_count: int
    max_turns: int
    started_at: datetime
    completed_at: datetime | None = None


@dataclass
class InterviewMessage:
    id: UUID
    session_id: UUID
    role: MessageRole
    content: str
    turn_number: int
    created_at: datetime


@dataclass
class EvaluationReport:
    id: UUID
    session_id: UUID
    score: int
    pros: str
    cons: str
    verdict: str
    raw_json: str
    generated_at: datetime
