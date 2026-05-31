-- Migration 002: job postings table
-- Stores vacantes created by recruiters.
-- recruiter_id references auth.users (FK checked on Supabase).

CREATE TABLE IF NOT EXISTS job_postings (
    id           UUID        PRIMARY KEY DEFAULT gen_random_uuid(),
    recruiter_id UUID        NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    title        TEXT        NOT NULL,
    description  TEXT        NOT NULL,
    tech_stack   TEXT        NOT NULL,
    language     TEXT        NOT NULL DEFAULT 'es',
    status       TEXT        NOT NULL DEFAULT 'active',
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS job_postings_recruiter_idx ON job_postings(recruiter_id);
