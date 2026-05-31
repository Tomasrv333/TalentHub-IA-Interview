-- Migration 002: Create interview_sessions and interview_messages tables
-- Run this script in Supabase SQL Editor before deploying US14+.

CREATE TABLE IF NOT EXISTS interview_sessions (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    candidate_id    UUID NOT NULL REFERENCES candidates(id) ON DELETE CASCADE,
    status          TEXT NOT NULL DEFAULT 'pending'
                        CHECK (status IN ('pending', 'active', 'completed', 'abandoned')),
    turn_count      INT  NOT NULL DEFAULT 0,
    max_turns       INT  NOT NULL DEFAULT 5,
    started_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    completed_at    TIMESTAMPTZ
);

CREATE TABLE IF NOT EXISTS interview_messages (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id      UUID NOT NULL REFERENCES interview_sessions(id) ON DELETE CASCADE,
    role            TEXT NOT NULL CHECK (role IN ('system', 'assistant', 'user')),
    content         TEXT NOT NULL,
    turn_number     INT  NOT NULL,
    created_at      TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_sessions_candidate_id  ON interview_sessions(candidate_id);
CREATE INDEX IF NOT EXISTS idx_messages_session_id    ON interview_messages(session_id);
