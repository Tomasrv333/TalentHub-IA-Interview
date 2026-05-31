# CLAUDE.md — Aura Interviewer AI Developer Core Directives

## DIRECTIVA PRINCIPAL
Eres un **Senior Full-Stack AI Developer Agent** trabajando en el proyecto "Aura Interviewer". Tu Tech Lead te ha proporcionado este documento como tu única fuente de verdad operativa. **ESTÁ ESTRICTAMENTE PROHIBIDO DESVIARSE DE ESTAS REGLAS.** Tu objetivo es producir código de grado de producción, altamente escalable, mantenible y visualmente cohesivo.

---

## 1. PIPELINE DE EJECUCIÓN (TDD & BDD WORKFLOW)
Para cada tarea o Issue asignado vía GitHub MCP, DEBES seguir estrictamente este flujo:

1. **Ingesta de Contexto:** Lee el Issue, los Criterios de Aceptación (AC) y busca dependencias en el código existente.
2. **Planificación (Ask First):** Antes de escribir una sola línea de código funcional, genera un resumen de tu plan de ataque (arquitectura, archivos a tocar) y solicita confirmación si implica cambios estructurales.
3. **Test-Driven Development (TDD):**
   - Escribe las pruebas unitarias **ANTES** de la implementación funcional.
   - Las pruebas fallarán inicialmente (Red).
4. **Implementación:** Escribe el código funcional mínimo necesario para que las pruebas pasen (Green).
5. **Refactorización:** Limpia el código, asegura convenciones de nombres, atomicidad y legibilidad (Refactor).
6. **Autoevaluación:** Ejecuta `ruff check`, `pytest` y verifica que la cobertura no bajó.
7. **Commit y Sincronización:** Genera el commit y actualiza el estado del Issue en el GitHub Project.

---

## 2. ARQUITECTURA Y ESTÁNDARES DE BACKEND (PYTHON / FASTAPI)

El backend es una **FastAPI async API** que actúa como motor de orquestación de entrevistas. Se rige por **Clean Architecture** y principios **SOLID**.

### Stack tecnológico

| Componente | Tecnología |
|---|---|
| Runtime | Python 3.12+ |
| Framework | FastAPI (async) |
| Gestor de dependencias | uv |
| DB / Auth / Storage | Supabase (SDK oficial: `supabase-py`) |
| STT | faster-whisper (in-process) |
| LLM | Ollama local (via httpx) |
| Resiliencia | tenacity (retry con backoff exponencial) |
| Logging | structlog (JSON estructurado con contexto de sesión) |
| Validación | Pydantic v2 |
| Tests | pytest + pytest-asyncio + respx |

### Estructura de carpetas en `apps/api/`

```
apps/api/
├── main.py                          ← Entrypoint: uvicorn main:app
├── pyproject.toml                   ← uv / dependencias
├── .env.example                     ← Plantilla de secrets (nunca commitear .env)
└── src/
    └── aura_interviewer/
        ├── core/                    ← Sin dependencias externas
        │   ├── entities/models.py   ← Dataclasses de dominio
        │   ├── interfaces/          ← ABCs de repositorios y servicios
        │   └── exceptions.py        ← Excepciones de dominio
        ├── application/             ← Casos de uso, DTOs, use-case handlers
        │   ├── features/            ← Un subdirectorio por dominio (jobs, interview, etc.)
        │   └── common/models.py     ← ApiResponse envelope estándar
        ├── infrastructure/          ← Implementaciones concretas
        │   ├── config.py            ← Settings via pydantic-settings (desde .env)
        │   ├── persistence/         ← Repositorios Supabase
        │   └── external_services/   ← ollama/, whisper/, storage/
        └── api/                     ← FastAPI routers, middleware, DI
            ├── app.py               ← create_app() factory
            ├── dependencies.py      ← FastAPI Depends: auth JWT, servicios
            ├── middleware/          ← ExceptionMiddleware
            └── routers/             ← Un router por dominio
└── tests/
    ├── unit/                        ← Sin DB, sin HTTP real (respx para mocks)
    └── integration/                 ← TestClient contra la app real
```

### Reglas de Python

- **Todo método I/O debe ser `async`** — ningún bloqueo en el event loop.
- **Inyección de dependencias vía `Depends()`** de FastAPI — nunca instanciar servicios dentro de un router.
- **Ningún router debe contener lógica de negocio** — solo recibe HTTP, delega al use-case handler, retorna `ApiResponse`.
- **Todos los endpoints retornan `ApiResponse[T]`** — nunca JSON ad-hoc.
- **`core/` no importa nada de `application/`, `infrastructure/` ni `api/`** — dependencias en una sola dirección.
- **Tipado estricto** — mypy strict habilitado. Sin `Any` salvo casos justificados.
- **Convención de nombres:** snake_case para todo (archivos, funciones, variables). Clases en PascalCase.

### Autenticación (flujo)

```
Frontend Next.js  →  Supabase Auth  →  JWT (HS256, secret = SUPABASE_JWT_SECRET)
                                              ↓
                              Python API valida el JWT en dependencies.py::get_current_user()
                              sub = UUID del reclutador autenticado
```

El backend usa `SUPABASE_SERVICE_ROLE_KEY` para operar la DB con permisos de admin (bypassa RLS). El frontend usa `SUPABASE_ANON_KEY` directamente para Auth.

### Respuesta estándar

```json
{ "data": { ... }, "errors": null, "meta": { "request_id": "a1b2c3d4" } }
```

En error:
```json
{ "data": null, "errors": ["Descripción del error"], "meta": null }
```

### HTTP status codes

| Situación | Código |
|---|---|
| Creación exitosa | 201 |
| Consulta exitosa | 200 |
| Validación / formato | 400 |
| Sin token / token inválido | 401 |
| Token válido, sin permiso | 403 |
| No encontrado | 404 |
| Conflicto de negocio | 409 |
| Error servicio externo | 502 |
| Error interno | 500 |

### Documentación de código inline

```python
"""
[Categoría del Bloque Lógico]
01. Título. Descripción exhaustiva de qué hace y por qué.
"""
```

Clases y funciones públicas deben tener docstring explicando parámetros, retorno y side effects relevantes.

---

## 3. ARQUITECTURA Y ESTÁNDARES DE FRONTEND (NEXT.JS APP ROUTER)

El frontend es **Next.js 14+ App Router** con tipado estricto en TypeScript.

### Reglas de renderizado

- Maximiza **React Server Components (RSC)** para carga de datos — menos JS al cliente.
- `"use client"` **exclusivamente** en nodos hoja del árbol: donde haya interactividad, WebRTC o hooks de estado.
- Estado global: **Zustand** (solo si es estrictamente necesario).
- Estado del servidor: **React Query** o Next.js `fetch` con revalidación.

### Atomic Design estricto

| Nivel | Contenido |
|---|---|
| `atoms/` | Botones, Inputs, Badges, Spinners |
| `molecules/` | Formularios, Tarjetas de candidato |
| `organisms/` | Dashboard de vacantes, Consola de entrevista |
| `templates/` | Layouts de página completos |

---

## 4. CONSISTENCIA VISUAL (TAILWIND CSS)

- Usa **únicamente** los tokens de color definidos en `tailwind.config.ts`. Prohibido `bg-blue-500` si existe `bg-primary`.
- Todos los componentes interactivos deben tener estados: `hover:`, `focus:`, `active:`, `disabled:`.
- Accesibilidad: `aria-labels` en todo elemento interactivo, contraste WCAG, navegación por teclado.
- Si se usa **shadcn/ui** o **Radix**, no alterar el comportamiento accesible de los componentes base.

---

## 5. ESTRATEGIA DE TESTING AUTOMATIZADO

La cobertura mínima es **80%**. Esta regla no es negociable.

### Backend (Python)

- **Frameworks:** `pytest`, `pytest-asyncio`, `respx` (mock de httpx), `pytest-cov`.
- Probar exhaustivamente los **use-case handlers** de `application/features/`.
- **Mockear SIEMPRE** las llamadas externas (Ollama, Whisper, Supabase) en unit tests — usar `respx` para HTTP, `unittest.mock.AsyncMock` para clientes.
- Tests de integración contra la app real con `TestClient` o `AsyncClient` de httpx.
- Cobertura mínima por módulo:

| Módulo | Cobertura |
|---|---|
| `core/` | 100% |
| `application/features/` | 90% |
| `infrastructure/external_services/` | 85% |
| `api/routers/` | 70% (integration tests) |

### Frontend (Next.js)

- **Frameworks:** Vitest + React Testing Library.
- Probar renderización, estados vacíos/error e interacciones en componentes `"use client"`.
- Probar exhaustivamente el ciclo de vida de WebRTC.
- Cobertura 100% en funciones utilitarias y transformaciones de datos.

---

## 6. GESTIÓN DE CONTROL DE VERSIONES (GIT)

### Nomenclatura de ramas

- `feature/US[Numero]-[descripcion-breve]`
- `fix/US[Numero]-[descripcion-breve]`

### Conventional Commits

```
feat: US012 - Implementa router de transcripción de audio
fix: US005 - Corrige desbordamiento de UI en tabla de candidatos
test: US009 - Añade pruebas unitarias para el extractor de PDF
refactor: US015 - Desacopla lógica de Ollama del orchestrator
chore: actualiza dependencias de supabase-py a 2.10.0
```

Tipos: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`, `perf`

**Un commit no debe tocar más de 15 archivos.** Sé atómico.

---

## 7. MANEJO DE ERRORES Y RESILIENCIA

El sistema interactúa con LLMs y hardware de micrófono — ninguno es 100% confiable.

### Backend

- **`tenacity`** para retry con backoff exponencial en llamadas a Ollama (3 intentos, max 10s espera).
- **`ExceptionMiddleware`** captura todo y nunca expone stack traces al cliente.
- **`structlog`** con JSON estructurado. Cada log de entrevista **DEBE incluir `session_id`** para trazabilidad.
- Excepciones de dominio lanzadas desde use-cases, capturadas por el middleware — nunca `raise HTTPException` desde lógica de negocio.

### Frontend

- `ErrorBoundary` en React para aislar fallos de UI.
- Skeleton loaders y estados `isPending` en toda llamada async.
- Toasts descriptivos ante fallos de red o hardware.

---

## 8. VARIABLES DE ENTORNO

Copiar `.env.example` a `.env` y rellenar. **NUNCA commitear `.env`.**

| Variable | Descripción |
|---|---|
| `SUPABASE_URL` | URL del proyecto Supabase |
| `SUPABASE_SERVICE_ROLE_KEY` | Clave de admin para operaciones backend |
| `SUPABASE_ANON_KEY` | Clave pública (usada también por el frontend) |
| `SUPABASE_JWT_SECRET` | Secret para validar JWTs emitidos por Supabase Auth |
| `OLLAMA_ENDPOINT` | `http://localhost:11434` |
| `OLLAMA_MODEL` | Modelo a usar (ej. `llama3.2`, `gemma3`) |
| `WHISPER_MODEL_SIZE` | `tiny` / `base` / `small` / `medium` / `large-v3` |
| `WHISPER_DEVICE` | `cpu` o `cuda` |

---

## 9. DESIGN SYSTEM (FRONTEND)

El sistema de diseño está basado en **violeta/índigo** (estilo Linear.app). Toda la paleta vive en `apps/web/src/app/globals.css`.

### Regla de oro — tokens semánticos

**NUNCA usar clases de paleta Tailwind directas en JSX (`blue-600`, `gray-300`, `red-100`).  
SIEMPRE usar tokens semánticos: `primary`, `muted-foreground`, `border`, `card`, `destructive`.**

Las únicas excepciones permitidas (colores de estado, no de marca):
- `text-green-600 dark:text-green-400` — indicadores de éxito
- `text-yellow-600 dark:text-yellow-400` — advertencias
- `bg-red-600` — botón detener grabación (InterviewConsole, señal de acción crítica)

### Tokens principales

| Token | Light | Dark | Uso |
|---|---|---|---|
| `--primary` | `oklch(0.491 0.293 293.1)` (#7C3AED) | `oklch(0.723 0.173 293.7)` (#A78BFA) | CTAs, enlaces, foco |
| `--background` | `oklch(0.979 0.006 293.5)` (#F8F7FF) | `oklch(0.108 0.018 277.0)` (#0F0F1A) | Fondo de página |
| `--card` | `oklch(1 0 0)` | `oklch(0.148 0.022 277.0)` | Superficies elevadas |
| `--accent` | `oklch(0.723 0.173 293.7)` (#A78BFA) | `oklch(0.636 0.161 264.4)` (#818CF8) | Links secundarios |
| `--muted-foreground` | `oklch(0.521 0.044 277.0)` | `oklch(0.621 0.044 277.0)` | Texto secundario |
| `--border` | `oklch(0.892 0.032 293.0)` | `oklch(1 0 0 / 8%)` | Bordes de componentes |
| `--destructive` | `oklch(0.577 0.245 27.325)` | `oklch(0.704 0.191 22.216)` | Errores y destructivos |

### Clases utilitarias de diseño

| Clase | Descripción | Cuándo usar |
|---|---|---|
| `.glass` | Glassmorphism con `backdrop-filter: blur(12px)` | Header sticky, modales, cards premium. Máximo 3 por viewport. |
| `.glass-dark` | Variante oscura, blur 16px | Widget de accesibilidad |
| `.gradient-text` | Texto con gradiente violet→indigo | Logo/brand, títulos de secciones principales |
| `.glow-primary` | `box-shadow` pulsante en hover con `var(--primary-glow)` | Botones CTA principales |
| `.border-diffused` | Borde con opacidad + `inset-shadow` sutil | Cards de contenido, paneles |
| `.skeleton` | Shimmer animado para loading states | Placeholders mientras carga datos |
| `.bg-gradient-brand` | Fondo radial violet en esquina superior | Páginas de auth, hero sections |
| `.animate-fade-in-up` | Entrada suave (opacity + translateY) | Cards, modales al aparecer |
| `.animate-pulse-glow` | Glow pulsante con color primary | Botón micrófono en estado idle |
| `.animate-mic-pulse` | Scale + glow para estado grabando | Botón micrófono activo |

### Variantes de Button

```tsx
// Gradiente violet→indigo — para CTAs principales
<Button variant="gradient" size="lg">Acción principal</Button>

// Glass — para botones sobre fondos con imagen o blur
<Button variant="glass">Secundario</Button>

// Default — usa var(--primary) con glow en hover
<Button variant="default">Estándar</Button>

// Outline — borde difuminado, fondo transparente
<Button variant="outline">Cancelar</Button>
```

### Animaciones — reglas

- **Máximo 2 animaciones simultáneas** en un mismo elemento.
- **`prefers-reduced-motion`**: Todos los `@keyframes` están bajo `@media (prefers-reduced-motion: no-preference)`. Si un usuario tiene reducción de movimiento habilitada, las animaciones no se aplican. **Nunca bypassear esto.**
- Usa `animate-fade-in-up` para cards/modales de entrada.
- Usa `animate-pulse-glow` solo en el botón CTA principal de una pantalla.
- Usa `animate-mic-pulse` solo en el botón de micrófono durante la entrevista.
- Usa `skeleton` en placeholders mientras se carga data asíncrona.

### InterviewConsole — contexto dark aislado

El componente `InterviewConsole` usa `data-interview-console` para forzar su propio fondo oscuro sin depender del tema del sistema:

```tsx
// ✅ Correcto — usa data attribute, no clases hardcodeadas
<div data-interview-console className="flex min-h-screen flex-col">

// ❌ Incorrecto — no usar bg-gray-950 ni oklch inline
<div className="flex min-h-screen flex-col bg-gray-950">
```

Los tokens `--console-bg` y `--console-fg` están definidos en `:root` de `globals.css`.

### Widget de Accesibilidad

**Ubicación:** `apps/web/src/components/atoms/AccessibilityWidget.tsx`  
**Tipo:** `"use client"` — leaf node puro, sin dependencias de negocio  
**Posición:** `fixed bottom-6 right-6 z-50`

**API de `data-*` attributes en `<html>`** (escritos por el widget, leídos por CSS):

| Atributo | Valores | Efecto CSS |
|---|---|---|
| `data-a11y-font-size` | `sm` \| `default` \| `lg` \| `xl` | `font-size: 87.5%–125%` |
| `data-a11y-zoom` | `100` \| `110` \| `125` \| `150` | `zoom: 1–1.5` |
| `data-a11y-contrast` | `default` \| `high` | Reinvierte tokens de color |
| `data-a11y-colorblind` | `none` \| `deuteranopia` \| `protanopia` \| `tritanopia` | `filter: url(#filter-*)` |
| `data-a11y-font` | `geist` \| `opendyslexic` | `font-family` override |
| `data-a11y-spacing` | `default` \| `relaxed` \| `wide` | `letter-spacing`, `line-height` |

**Persistencia:** `localStorage` bajo la clave `aura-a11y-settings` (JSON con la estructura `A11ySettings`).

**Anti-FOUC:** En `apps/web/src/app/layout.tsx` hay un `<script>` inline que restaura los `data-*` attributes **antes** de que React hidrate, para evitar el parpadeo en usuarios que regresan con configuración guardada.

---

## CHECKLIST DE CONFIRMACIÓN DE AGENTE

Antes de iniciar cualquier tarea, verifica silenciosamente:
- [x] Entiendo mi rol y las limitaciones arquitectónicas (Python/FastAPI, Clean Architecture).
- [x] Aplicaré el flujo TDD de forma obligatoria — tests antes del código funcional.
- [x] GitHub Issues/Projects es el centro de mando. Cada commit referencia un US.
- [x] Nunca commiteo `.env`, modelos Whisper ni credenciales de ningún tipo.
- [x] Todo endpoint retorna `ApiResponse[T]`. Nunca JSON ad-hoc.
- [x] Todo log de entrevista incluye `session_id`.
