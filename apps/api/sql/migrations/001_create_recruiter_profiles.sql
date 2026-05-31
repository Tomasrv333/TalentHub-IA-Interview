-- Migration 001: recruiter profile table
-- Stores company name and logo URL per authenticated recruiter.
-- id is the Supabase auth.users UUID — one row per user.

CREATE TABLE IF NOT EXISTS recruiter_profiles (
    id           UUID PRIMARY KEY REFERENCES auth.users(id) ON DELETE CASCADE,
    company_name TEXT        NOT NULL DEFAULT '',
    logo_url     TEXT,
    created_at   TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at   TIMESTAMPTZ NOT NULL DEFAULT NOW()
);
