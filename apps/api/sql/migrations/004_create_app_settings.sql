-- Migration 004: Create app_settings table for admin configuration (US29)
-- Stores key-value pairs for runtime configuration (no restart needed).
CREATE TABLE IF NOT EXISTS app_settings (
    key         TEXT PRIMARY KEY,
    value       TEXT NOT NULL,
    description TEXT,
    updated_at  TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

-- Valores iniciales
INSERT INTO app_settings (key, value, description) VALUES
  ('llm_temperature',    '0.7',  'Temperatura del LLM (0.0 - 1.0)'),
  ('interview_max_turns','5',    'Número máximo de turnos por entrevista'),
  ('seed_questions_count','3',   'Número de preguntas semilla a generar')
ON CONFLICT (key) DO NOTHING;
