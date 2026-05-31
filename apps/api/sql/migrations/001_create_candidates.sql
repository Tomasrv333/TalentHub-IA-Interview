-- Migration 001: Create candidates table
-- Run this script in Supabase SQL Editor before deploying US09/US10.

CREATE TABLE IF NOT EXISTS candidates (
    id              UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    job_posting_id  UUID NOT NULL REFERENCES job_postings(id) ON DELETE CASCADE,
    full_name       TEXT NOT NULL,
    email           TEXT NOT NULL,
    cv_url          TEXT,
    cv_text         TEXT,
    applied_at      TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT uq_candidate_email_job UNIQUE (email, job_posting_id)
);

-- Index para búsquedas por vacante (US25 - listado de candidatos)
CREATE INDEX IF NOT EXISTS idx_candidates_job_posting_id ON candidates(job_posting_id);
