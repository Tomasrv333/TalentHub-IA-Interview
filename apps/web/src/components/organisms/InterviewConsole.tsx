'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { useRouter } from 'next/navigation'

// ─── Types ─────────────────────────────────────────────────────────────────────

interface SeedQuestion { index: number; question: string }

interface ChatMessage {
  role: 'assistant' | 'user'
  content: string
  turnNumber: number
}

type UIState = 'initializing' | 'idle' | 'listening' | 'processing' | 'speaking' | 'finished' | 'error'

interface InterviewConsoleProps {
  jobId: string
  candidateId: string
}

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000'

// ─── Main component ─────────────────────────────────────────────────────────────

export default function InterviewConsole({ jobId, candidateId }: InterviewConsoleProps) {
  const router = useRouter()

  const [sessionId, setSessionId] = useState<string | null>(null)
  const [questions, setQuestions] = useState<SeedQuestion[]>([])
  const [history, setHistory] = useState<ChatMessage[]>([])
  const [turnCount, setTurnCount] = useState(0)
  const maxTurns = 5

  const [uiState, setUiState] = useState<UIState>('initializing')
  const [errorMsg, setErrorMsg] = useState<string | null>(null)
  const [retryCount, setRetryCount] = useState(0)
  const MAX_RETRIES = 3

  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const audioChunksRef = useRef<Blob[]>([])
  const streamRef = useRef<MediaStream | null>(null)
  const synthRef = useRef<SpeechSynthesis | null>(null)
  const chatEndRef = useRef<HTMLDivElement>(null)

  useEffect(() => {
    if (!candidateId) { setErrorMsg('Candidato no identificado.'); setUiState('error'); return }
    initSession()
    synthRef.current = window.speechSynthesis
    return () => {
      streamRef.current?.getTracks().forEach(t => t.stop())
      synthRef.current?.cancel()
    }
  }, [])

  useEffect(() => {
    chatEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [history])

  async function initSession() {
    try {
      const res = await fetch(`${API_URL}/api/v1/interview/sessions`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ candidate_id: candidateId }),
      })
      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        throw new Error(body?.errors?.[0] ?? 'Error al iniciar la sesión.')
      }
      const body = await res.json()
      const { session_id, opening_message, questions: qs } = body.data
      setSessionId(session_id)
      setQuestions(qs)

      const opening: ChatMessage = { role: 'assistant', content: opening_message, turnNumber: 0 }
      const firstQ: ChatMessage = { role: 'assistant', content: qs[0]?.question ?? '', turnNumber: 0 }
      setHistory([opening, firstQ])
      setUiState('idle')
      speak(opening_message + ' ' + (qs[0]?.question ?? ''))
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Error al inicializar la entrevista.')
      setUiState('error')
    }
  }

  // ─── TTS ───────────────────────────────────────────────────────────────────

  function speak(text: string) {
    const synth = synthRef.current
    if (!synth) return
    synth.cancel()
    const utt = new SpeechSynthesisUtterance(text)
    utt.lang = 'es-ES'
    utt.rate = 1.0
    setUiState('speaking')
    utt.onend = () => setUiState('idle')
    utt.onerror = () => setUiState('idle')
    synth.speak(utt)
  }

  function stopSpeech() {
    synthRef.current?.cancel()
    setUiState('idle')
  }

  function repeatLastMessage() {
    const last = [...history].reverse().find(m => m.role === 'assistant')
    if (last) speak(last.content)
  }

  // ─── Recording ─────────────────────────────────────────────────────────────

  async function startRecording() {
    if (uiState === 'speaking') synthRef.current?.cancel()
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      streamRef.current = stream
      audioChunksRef.current = []
      const recorder = new MediaRecorder(stream, { mimeType: 'audio/webm' })
      recorder.ondataavailable = (e) => { if (e.data.size > 0) audioChunksRef.current.push(e.data) }
      recorder.start()
      mediaRecorderRef.current = recorder
      setUiState('listening')
    } catch {
      setErrorMsg('No se pudo acceder al micrófono.')
      setUiState('error')
    }
  }

  async function stopRecording() {
    return new Promise<Blob>((resolve) => {
      const recorder = mediaRecorderRef.current
      if (!recorder) return
      recorder.onstop = () => {
        const blob = new Blob(audioChunksRef.current, { type: 'audio/webm' })
        streamRef.current?.getTracks().forEach(t => t.stop())
        resolve(blob)
      }
      recorder.stop()
    })
  }

  // ─── Turn submit ────────────────────────────────────────────────────────────

  function classifyError(msg: string): string {
    if (msg.toLowerCase().includes('llm') || msg.toLowerCase().includes('ollama') || msg.toLowerCase().includes('gemini')) {
      return 'El servicio de IA está tardando más de lo esperado. Dame un segundo para procesar...'
    }
    if (msg.toLowerCase().includes('audio') || msg.toLowerCase().includes('whisper')) {
      return 'No se detectó audio claro. Por favor intenta responder de nuevo.'
    }
    return msg
  }

  async function handleTurnSubmit() {
    if (!sessionId) return
    setUiState('processing')

    let audioBlob: Blob
    try {
      audioBlob = await stopRecording()
    } catch {
      setErrorMsg('Error al detener la grabación.')
      setUiState('idle')
      return
    }

    const formData = new FormData()
    formData.append('audio', audioBlob, 'recording.webm')
    formData.append('language', 'es')

    try {
      const res = await fetch(`${API_URL}/api/v1/interview/sessions/${sessionId}/turn`, {
        method: 'POST',
        body: formData,
      })
      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        throw new Error(body?.errors?.[0] ?? 'Error al procesar la respuesta.')
      }
      const body = await res.json()
      const { transcription, assistant_reply, is_finished, turn_number } = body.data

      setHistory(prev => [
        ...prev,
        { role: 'user', content: transcription, turnNumber: turn_number },
        { role: 'assistant', content: assistant_reply, turnNumber: turn_number },
      ])
      setTurnCount(turn_number)
      setRetryCount(0)

      if (is_finished) {
        setUiState('finished')
        speak(assistant_reply)
        setTimeout(() => router.push(`/apply/${jobId}/thanks`), 6000)
      } else {
        speak(assistant_reply)
      }
    } catch (err) {
      const rawMsg = err instanceof Error ? err.message : 'Error inesperado.'
      const friendlyMsg = classifyError(rawMsg)
      if (retryCount + 1 >= MAX_RETRIES) {
        setErrorMsg(
          `No fue posible procesar tu respuesta tras ${MAX_RETRIES} intentos. ` +
          'La sesión ha sido pausada. Puedes cerrar esta ventana y contactar al reclutador.'
        )
        setUiState('error')
      } else {
        setRetryCount(r => r + 1)
        setErrorMsg(`${friendlyMsg} (intento ${retryCount + 1}/${MAX_RETRIES})`)
        setUiState('idle')
      }
    }
  }

  function cancelRecording() {
    mediaRecorderRef.current?.stop()
    audioChunksRef.current = []
    streamRef.current?.getTracks().forEach(t => t.stop())
    setUiState('idle')
  }

  // ─── Render ─────────────────────────────────────────────────────────────────

  if (uiState === 'initializing') return <LoadingScreen message="Preparando tu entrevista con IA..." />
  if (uiState === 'error')        return <ErrorScreen message={errorMsg ?? 'Error desconocido.'} />
  if (uiState === 'finished')     return <LoadingScreen message="Entrevista completada. Redirigiendo..." />

  return (
    <div data-interview-console className="flex min-h-screen flex-col">
      {/* Header */}
      <header className="border-b border-[oklch(1_0_0/12%)] px-4 py-3">
        <div className="mx-auto flex max-w-2xl items-center justify-between">
          <span className="text-sm font-medium text-[oklch(0.85_0.01_277)]">Entrevista técnica</span>
          <div className="flex items-center gap-2 text-xs text-[oklch(0.7_0.02_277)]">
            <span>Turno</span>
            <span className="font-bold text-[oklch(0.95_0.01_293)]">{turnCount}</span>
            <span>/</span>
            <span>{maxTurns}</span>
            {/* Progress bar */}
            <div className="ml-2 h-1.5 w-20 overflow-hidden rounded-full bg-[oklch(1_0_0/15%)]">
              <div
                className="h-full rounded-full bg-primary transition-all duration-500"
                style={{ width: `${(turnCount / maxTurns) * 100}%` }}
              />
            </div>
          </div>
        </div>
      </header>

      {/* Chat history */}
      <main className="flex-1 overflow-y-auto px-4 py-6">
        <div className="mx-auto max-w-2xl space-y-4">
          {history.map((msg, i) => (
            <ChatBubble key={i} message={msg} />
          ))}
          <div ref={chatEndRef} />
        </div>
      </main>

      {/* Retry error banner */}
      {errorMsg && uiState === 'idle' && (
        <div className="border-t border-yellow-500/20 bg-yellow-500/10 px-4 py-2 text-center text-xs text-yellow-400">
          {errorMsg} — Reintento {retryCount}/{MAX_RETRIES}
        </div>
      )}

      {/* Controls */}
      <footer className="border-t border-[oklch(1_0_0/14%)] bg-[oklch(0.13_0.018_277/70%)] px-4 py-5">
        <div className="mx-auto flex max-w-2xl flex-col items-center gap-4">
          <StateIndicator state={uiState} />

          <div className="flex items-center gap-3">
            {uiState === 'speaking' && (
              <>
                <button
                  onClick={stopSpeech}
                  aria-label="Silenciar"
                  className="rounded-full bg-[oklch(1_0_0/14%)] px-4 py-2 text-xs text-[oklch(0.85_0.01_277)] hover:bg-[oklch(1_0_0/22%)] hover:text-white transition-all"
                >
                  🔇 Silenciar
                </button>
                <button
                  onClick={repeatLastMessage}
                  aria-label="Repetir"
                  className="rounded-full bg-[oklch(1_0_0/14%)] px-4 py-2 text-xs text-[oklch(0.85_0.01_277)] hover:bg-[oklch(1_0_0/22%)] hover:text-white transition-all"
                >
                  🔁 Repetir
                </button>
              </>
            )}

            {uiState === 'idle' && (
              <button
                onClick={startRecording}
                aria-label="Pulsar para hablar"
                className="flex h-16 w-16 items-center justify-center rounded-full bg-primary text-2xl shadow-lg animate-pulse-glow transition-transform hover:scale-105 hover:opacity-90 focus:outline-none focus:ring-2 focus:ring-primary/50"
              >
                🎤
              </button>
            )}

            {uiState === 'listening' && (
              <>
                <button
                  onClick={cancelRecording}
                  aria-label="Cancelar grabación"
                  className="rounded-full bg-[oklch(1_0_0/14%)] px-4 py-2 text-xs text-[oklch(0.85_0.01_277)] hover:bg-[oklch(1_0_0/22%)] hover:text-white transition-all"
                >
                  Cancelar
                </button>
                <button
                  onClick={handleTurnSubmit}
                  aria-label="Enviar respuesta"
                  className="flex h-16 w-16 animate-pulse items-center justify-center rounded-full bg-red-600 text-2xl shadow-lg hover:bg-red-500 focus:outline-none focus:ring-2 focus:ring-red-400"
                >
                  ⏹
                </button>
              </>
            )}

            {uiState === 'processing' && (
              <div className="flex flex-col items-center gap-2">
                <div className="flex h-16 w-16 items-center justify-center rounded-full bg-[oklch(1_0_0/14%)]">
                  <div className="h-6 w-6 animate-spin rounded-full border-2 border-primary border-t-transparent" />
                </div>
                <p className="text-xs text-yellow-400 animate-pulse">
                  Dame un segundo para procesar...
                </p>
              </div>
            )}
          </div>

          <p className="text-xs text-[oklch(0.65_0.02_277)]">
            {uiState === 'idle' && 'Presiona el micrófono para responder'}
            {uiState === 'listening' && 'Grabando... presiona ⏹ cuando termines'}
            {uiState === 'speaking' && 'La IA está hablando'}
          </p>
        </div>
      </footer>
    </div>
  )
}

// ─── Sub-components ─────────────────────────────────────────────────────────────

function ChatBubble({ message }: { message: ChatMessage }) {
  const isAssistant = message.role === 'assistant'
  return (
    <div className={`flex ${isAssistant ? 'justify-start' : 'justify-end'}`}>
      <div className={[
        'max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed',
        isAssistant
          ? 'rounded-tl-sm bg-[oklch(0.22_0.025_277)] text-[oklch(0.92_0.008_293)]'
          : 'rounded-tr-sm bg-primary text-primary-foreground',
      ].join(' ')}>
        {message.content}
      </div>
    </div>
  )
}

function StateIndicator({ state }: { state: UIState }) {
  const configs: Record<UIState, { color: string; label: string }> = {
    initializing: { color: 'bg-[oklch(0.6_0.02_277)]',       label: 'Iniciando'   },
    idle:         { color: 'bg-green-500',                    label: 'Listo'       },
    listening:    { color: 'bg-red-500 animate-pulse',        label: 'Escuchando'  },
    processing:   { color: 'bg-yellow-500 animate-pulse',     label: 'Procesando'  },
    speaking:     { color: 'bg-primary animate-pulse',        label: 'IA hablando' },
    finished:     { color: 'bg-accent',                       label: 'Completada'  },
    error:        { color: 'bg-red-700',                      label: 'Error'       },
  }
  const cfg = configs[state]
  return (
    <div className="flex items-center gap-2">
      <div className={`h-2.5 w-2.5 rounded-full ${cfg.color}`} aria-hidden="true" />
      <span className="text-xs text-[oklch(0.7_0.02_277)]">{cfg.label}</span>
    </div>
  )
}

function LoadingScreen({ message }: { message: string }) {
  return (
    <div data-interview-console className="flex min-h-screen flex-col items-center justify-center">
      <div className="mb-4 h-10 w-10 animate-spin rounded-full border-4 border-primary border-t-transparent" />
      <p className="text-sm opacity-50">{message}</p>
    </div>
  )
}

function ErrorScreen({ message }: { message: string }) {
  return (
    <div data-interview-console className="flex min-h-screen flex-col items-center justify-center px-4 text-center">
      <p className="text-4xl">⚠️</p>
      <h1 className="mt-4 text-lg font-semibold">Ocurrió un error</h1>
      <p className="mt-2 text-sm opacity-50">{message}</p>
    </div>
  )
}
