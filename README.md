# Aura Interviewer MVP 🎙️🤖

> **The Internal Talent Validator:** Un agente de inteligencia artificial autónomo diseñado para conducir entrevistas técnicas por voz en tiempo real, evaluando candidatos a través de la ingesta de su CV y la interacción dinámica.

## 🚀 Visión General
Aura Interviewer es una solución *API-first* construida para descentralizar y automatizar el filtro técnico en procesos de selección. Diseñado con una arquitectura limpia y escalable, el sistema orquesta modelos LLM y STT ejecutados localmente para garantizar privacidad de datos y eliminar costos de inferencia por token, sentando las bases para una futura adopción B2B/Multi-tenant.

## 🏗️ Arquitectura y Flujo de Datos
El sistema está diseñado bajo principios SOLID y Clean Architecture, garantizando alta mantenibilidad y separación de responsabilidades:
* **Frontend (Next.js App Router):** Componentes atómicos e interfaces reactivas. Maneja la captura de audio vía WebRTC y la síntesis de voz (TTS).
* **Backend (.NET Core API):** Motor de orquestación. Gestiona la ingesta de documentos (PDF), el estado de la máquina de la entrevista y el pipeline de datos asíncrono.
* **AI Layer (Local-First):** * **LLM:** Llama 3 (vía Ollama) para el razonamiento y generación de preguntas técnicas parametrizadas.
    * **STT:** OpenAI Whisper local para la transcripción de audio a texto con latencia ultra baja.
* **Base de Datos:** PostgreSQL (Supabase) para la persistencia del estado de sesión y reportes de evaluación.

## 💻 Requisitos del Sistema
Dado que el motor de IA se ejecuta de forma local para garantizar costo cero en inferencia, se recomienda el siguiente hardware:
* **RAM:** 16 GB mínimo (32 GB recomendados para concurrencia fluida).
* **CPU:** Procesador multi-núcleo moderno (Apple Silicon M1/M2 o equivalentes en x86).
* **Dependencias:** Node.js (v18+), .NET 8 SDK, Ollama instalado y corriendo localmente, Docker (opcional para Whisper).

## ⚙️ Instalación y Ejecución
(En construcción...)

## 👨‍💻 Autor
**Tomás**
Systems Engineer | Full-Stack Developer | Tech Lead
* [LinkedIn](https://www.linkedin.com/in/tomasrvar)
* [Portafolio Web](https://tomasrvar.netlify.app)