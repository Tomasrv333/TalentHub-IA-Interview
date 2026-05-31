# Aura Interviewer MVP

> **The Internal Talent Validator:** Un agente de inteligencia artificial autónomo diseñado para conducir entrevistas técnicas por voz en tiempo real, evaluando candidatos a través de la ingesta de su CV y la interacción dinámica.

## Visión General

Aura Interviewer automatiza el filtro técnico en procesos de selección. El sistema orquesta modelos LLM y STT ejecutados **localmente** para garantizar privacidad de datos y costo de inferencia cero, con bases sólidas para adopción B2B/Multi-tenant.

---

## Arquitectura

```
┌─────────────────────┐    JWT     ┌──────────────────────┐
│  Frontend (Next.js) │ ────────▶  │  Backend (FastAPI)   │
│  App Router + RSC   │            │  Python 3.12 / uv    │
│  Supabase Auth SDK  │            │  Clean Architecture  │
└─────────────────────┘            └──────────┬───────────┘
                                              │
              ┌───────────────────────────────┼──────────────────────────┐
              │                               │                          │
    ┌─────────▼──────────┐        ┌──────────▼───────┐      ┌──────────▼────────┐
    │  Supabase           │        │  Ollama (local)   │      │  faster-whisper   │
    │  PostgreSQL + Auth  │        │  LLM inference    │      │  STT in-process   │
    │  + Storage (CVs)    │        │  (llama3, gemma3) │      │  (GGML model)     │
    └────────────────────┘        └──────────────────┘      └───────────────────┘
```

### Flujo de autenticación

1. El reclutador inicia sesión en el **frontend** directamente con **Supabase Auth**.
2. Supabase emite un **JWT** firmado con `SUPABASE_JWT_SECRET`.
3. El frontend envía ese JWT en cada request al backend en `Authorization: Bearer <token>`.
4. El backend **valida el JWT** localmente (sin round-trip a Supabase) y extrae el `sub` (UUID del reclutador).
5. El backend usa `SUPABASE_SERVICE_ROLE_KEY` para operar la DB con permisos de admin.

---

## Stack Tecnológico

| Capa | Tecnología |
|---|---|
| Frontend | Next.js 14+ App Router, TypeScript, Tailwind CSS, shadcn/ui |
| Backend | Python 3.12, FastAPI (async), uv |
| Auth | Supabase Auth (frontend) + validación JWT (backend) |
| Base de datos | Supabase PostgreSQL (via supabase-py SDK) |
| Storage | Supabase Storage (CVs, logos de empresa) |
| LLM | Ollama (local) — modelo configurable |
| STT | faster-whisper (in-process, GGML) |
| Resiliencia | tenacity (retry + backoff exponencial) |
| Logging | structlog (JSON estructurado) |
| Tests Backend | pytest + pytest-asyncio + respx |
| Tests Frontend | Vitest + React Testing Library |

---

## Requisitos del Sistema

- **RAM:** 8 GB mínimo (16 GB recomendados para modelo Whisper medium+)
- **Python:** 3.12+
- **Node.js:** 18+
- **uv:** instalado globalmente (`pip install uv` o `curl -LsSf https://astral.sh/uv/install.sh | sh`)
- **Ollama:** instalado y corriendo localmente con al menos un modelo descargado
- **Whisper model:** archivo GGML descargado en `apps/api/models/whisper/`

---

## Instalación

### Backend

```bash
cd apps/api

# 1. Instalar dependencias con uv
uv sync

# 2. Configurar secrets
cp .env.example .env
# → Editar .env con tus credenciales de Supabase y modelo Ollama

# 3. Levantar el servidor de desarrollo
uv run uvicorn main:app --reload --port 8000
```

### Frontend

```bash
cd apps/web
npm install
npm run dev
```

---

## Variables de Entorno (Backend)

Ver [`.env.example`](apps/api/.env.example) para la lista completa. Las críticas:

| Variable | Dónde obtenerla |
|---|---|
| `SUPABASE_URL` | Supabase Dashboard → Settings → API |
| `SUPABASE_SERVICE_ROLE_KEY` | Supabase Dashboard → Settings → API |
| `SUPABASE_ANON_KEY` | Supabase Dashboard → Settings → API |
| `SUPABASE_JWT_SECRET` | Supabase Dashboard → Settings → API → JWT Secret |
| `OLLAMA_MODEL` | El modelo que tengas descargado en Ollama |

---

## Estructura del Proyecto

```
Tomas/
├── apps/
│   ├── api/                    ← Backend FastAPI
│   │   ├── main.py
│   │   ├── pyproject.toml
│   │   ├── .env.example
│   │   └── src/aura_interviewer/
│   │       ├── core/           ← Dominio puro (sin deps externas)
│   │       ├── application/    ← Casos de uso + DTOs
│   │       ├── infrastructure/ ← Supabase, Ollama, Whisper
│   │       └── api/            ← Routers FastAPI + Middleware
│   └── web/                    ← Frontend Next.js
├── backlog.md                  ← Historias de Usuario (US01–US30)
├── CLAUDE.md                   ← Directivas del agente
└── README.md
```

---

## Backlog

30 historias de usuario documentadas en [`backlog.md`](backlog.md), desde autenticación (US01) hasta limpieza automática (US30).

---

## Autor

**Tomás**  
Systems Engineer | Full-Stack Developer | Tech Lead  
[LinkedIn](https://www.linkedin.com/in/tomasrvar) · [Portafolio](https://tomasrvar.netlify.app)
