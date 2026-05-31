-- Migration 003: Create evaluation_reports table
CREATE TABLE IF NOT EXISTS evaluation_reports (
    id           UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    session_id   UUID NOT NULL REFERENCES interview_sessions(id) ON DELETE CASCADE,
    score        INT  NOT NULL CHECK (score BETWEEN 0 AND 100),
    pros         TEXT NOT NULL,
    cons         TEXT NOT NULL,
    verdict      TEXT NOT NULL,
    raw_json     TEXT NOT NULL,
    generated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_report_session UNIQUE (session_id)
);

CREATE INDEX IF NOT EXISTS idx_reports_session_id ON evaluation_reports(session_id);
