'use client'

import { useCallback, useEffect, useRef, useState } from 'react'
import { useRouter } from 'next/navigation'

// ─── Tipos ────────────────────────────────────────────────────────────────────

interface SeedQuestion { index: number; question: string }

interface ChatMessage {
  role: 'assistant' | 'user'
  content: string
  turnNumber: number
}

// US21 — Máquina de estados de la UI
type UIState = 'initializing' | 'idle' | 'listening' | 'processing' | 'speaking' | 'finished' | 'error'

interface InterviewConsoleProps {
  jobId: string
  candidateId: string
}

const API_URL = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000'

// ─── Componente principal ─────────────────────────────────────────────────────

export default function InterviewConsole({ jobId, candidateId }: InterviewConsoleProps) {
  const router = useRouter()

  // Estado de sesión
  const [sessionId, setSessionId] = useState<string | null>(null)
  const [questions, setQuestions] = useState<SeedQuestion[]>([])
  const [history, setHistory] = useState<ChatMessage[]>([])
  const [turnCount, setTurnCount] = useState(0)
  const maxTurns = 5

  // US21 — estado de UI
  const [uiState, setUiState] = useState<UIState>('initializing')
  const [errorMsg, setErrorMsg] = useState<string | null>(null)

  // US22 — reintentos
  const [retryCount, setRetryCount] = useState(0)
  const MAX_RETRIES = 3

  // Audio — US15
  const mediaRecorderRef = useRef<MediaRecorder | null>(null)
  const audioChunksRef = useRef<Blob[]>([])
  const streamRef = useRef<MediaStream | null>(null)

  // TTS — US20
  const synthRef = useRef<SpeechSynthesis | null>(null)
  const chatEndRef = useRef<HTMLDivElement>(null)

  // ─── Inicialización de sesión ──────────────────────────────────────────────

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

      // Primer mensaje del asistente
      const opening: ChatMessage = { role: 'assistant', content: opening_message, turnNumber: 0 }
      const firstQ: ChatMessage = { role: 'assistant', content: qs[0]?.question ?? '', turnNumber: 0 }
      setHistory([opening, firstQ])
      setUiState('idle')

      // US20 — habla la primera pregunta
      speak(opening_message + ' ' + (qs[0]?.question ?? ''))
    } catch (err) {
      setErrorMsg(err instanceof Error ? err.message : 'Error al inicializar la entrevista.')
      setUiState('error')
    }
  }

  // ─── TTS — US20 ───────────────────────────────────────────────────────────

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

  // ─── Captura de audio — US15 ──────────────────────────────────────────────

  async function startRecording() {
    // AC21.1 — no puede grabar mientras la IA habla
    if (uiState === 'speaking') { synthRef.current?.cancel(); }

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

  // ─── Envío del turno — US16 + US17 + US19 ────────────────────────────────

  // US28 — mensajes de fallback según tipo de error
  function classifyError(msg: string): string {
    if (msg.toLowerCase().includes('llm') || msg.toLowerCase().includes('ollama') || msg.toLowerCase().includes('gemini') || msg.toLowerCase().includes('ia')) {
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

      // US18 — agregar al historial en orden cronológico
      setHistory(prev => [
        ...prev,
        { role: 'user', content: transcription, turnNumber: turn_number },
        { role: 'assistant', content: assistant_reply, turnNumber: turn_number },
      ])
      setTurnCount(turn_number)
      setRetryCount(0)

      if (is_finished) {
        // US23 — AC23.1 redirige a página de agradecimiento
        setUiState('finished')
        speak(assistant_reply)
        setTimeout(() => router.push(`/apply/${jobId}/thanks`), 6000)
      } else {
        speak(assistant_reply)
      }
    } catch (err) {
      const rawMsg = err instanceof Error ? err.message : 'Error inesperado.'
      const friendlyMsg = classifyError(rawMsg)

      // US28 AC28.1 — tras MAX_RETRIES, informar y pausar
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

  // US22 — cancelar última grabación
  function cancelRecording() {
    mediaRecorderRef.current?.stop()
    audioChunksRef.current = []
    streamRef.current?.getTracks().forEach(t => t.stop())
    setUiState('idle')
  }

  // ─── Render ───────────────────────────────────────────────────────────────

  if (uiState === 'initializing') return <LoadingScreen message="Preparando tu entrevista con IA..." />
  if (uiState === 'error') return <ErrorScreen message={errorMsg ?? 'Error desconocido.'} />
  if (uiState === 'finished') return <LoadingScreen message="Entrevista completada. Redirigiendo..." />

  return (
    <div className="flex min-h-screen flex-col bg-gray-950 text-white">
      {/* Header */}
      <header className="border-b border-gray-800 px-4 py-3">
        <div className="mx-auto flex max-w-2xl items-center justify-between">
          <span className="text-sm font-medium text-gray-300">Entrevista técnica</span>
          <div className="flex items-center gap-2 text-xs text-gray-500">
            <span>Turno</span>
            <span className="font-bold text-white">{turnCount}</span>
            <span>/</span>
            <span>{maxTurns}</span>
            {/* Barra de progreso */}
            <div className="ml-2 h-1.5 w-20 overflow-hidden rounded-full bg-gray-800">
              <div
                className="h-full rounded-full bg-blue-500 transition-all duration-500"
                style={{ width: `${(turnCount / maxTurns) * 100}%` }}
              />
            </div>
          </div>
        </div>
      </header>

      {/* Historial de chat — US27 */}
      <main className="flex-1 overflow-y-auto px-4 py-6">
        <div className="mx-auto max-w-2xl space-y-4">
          {history.map((msg, i) => (
            <ChatBubble key={i} message={msg} />
          ))}
          <div ref={chatEndRef} />
        </div>
      </main>

      {/* Error de reintento — US22 */}
      {errorMsg && uiState === 'idle' && (
        <div className="border-t border-yellow-800 bg-yellow-950 px-4 py-2 text-center text-xs text-yellow-400">
          {errorMsg} — Reintento {retryCount}/{MAX_RETRIES}
        </div>
      )}

      {/* Controles — US21 */}
      <footer className="border-t border-gray-800 px-4 py-5">
        <div className="mx-auto flex max-w-2xl flex-col items-center gap-4">
          {/* Indicador de estado — US21 */}
          <StateIndicator state={uiState} />

          {/* Botones de control */}
          <div className="flex items-center gap-3">
            {/* US20 — mutear/repetir */}
            {uiState === 'speaking' && (
              <>
                <button onClick={stopSpeech} aria-label="Silenciar" className="rounded-full bg-gray-800 px-4 py-2 text-xs text-gray-300 hover:bg-gray-700">
                  🔇 Silenciar
                </button>
                <button onClick={repeatLastMessage} aria-label="Repetir" className="rounded-full bg-gray-800 px-4 py-2 text-xs text-gray-300 hover:bg-gray-700">
                  🔁 Repetir
                </button>
              </>
            )}

            {/* Micrófono principal */}
            {(uiState === 'idle') && (
              <button
                onClick={startRecording}
                aria-label="Pulsar para hablar"
                className="flex h-16 w-16 items-center justify-center rounded-full bg-blue-600 text-2xl shadow-lg transition-transform hover:scale-105 hover:bg-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-400"
              >
                🎤
              </button>
            )}

            {uiState === 'listening' && (
              <>
                <button
                  onClick={cancelRecording}
                  aria-label="Cancelar grabación"
                  className="rounded-full bg-gray-700 px-4 py-2 text-xs text-gray-300 hover:bg-gray-600"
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
                <div className="flex h-16 w-16 items-center justify-center rounded-full bg-gray-700">
                  <div className="h-6 w-6 animate-spin rounded-full border-2 border-blue-400 border-t-transparent" />
                </div>
                {/* US28 — mensaje de fallback mientras procesa */}
                <p className="text-xs text-yellow-400 animate-pulse">
                  Dame un segundo para procesar...
                </p>
              </div>
            )}
          </div>

          <p className="text-xs text-gray-500">
            {uiState === 'idle' && 'Presiona el micrófono para responder'}
            {uiState === 'listening' && 'Grabando... presiona ⏹ cuando termines'}
            {uiState === 'processing' && ''}
            {uiState === 'speaking' && 'La IA está hablando'}
          </p>
        </div>
      </footer>
    </div>
  )
}

// ─── Sub-componentes ──────────────────────────────────────────────────────────

function ChatBubble({ message }: { message: ChatMessage }) {
  const isAssistant = message.role === 'assistant'
  return (
    <div className={`flex ${isAssistant ? 'justify-start' : 'justify-end'}`}>
      <div className={`max-w-[80%] rounded-2xl px-4 py-3 text-sm leading-relaxed
        ${isAssistant
          ? 'rounded-tl-sm bg-gray-800 text-gray-100'
          : 'rounded-tr-sm bg-blue-600 text-white'
        }`}>
        {message.content}
      </div>
    </div>
  )
}

function StateIndicator({ state }: { state: UIState }) {
  const configs: Record<UIState, { color: string; label: string }> = {
    initializing: { color: 'bg-gray-500', label: 'Iniciando' },
    idle:         { color: 'bg-green-500', label: 'Listo' },
    listening:    { color: 'bg-red-500 animate-pulse', label: 'Escuchando' },
    processing:   { color: 'bg-yellow-500 animate-pulse', label: 'Procesando' },
    speaking:     { color: 'bg-blue-500 animate-pulse', label: 'IA hablando' },
    finished:     { color: 'bg-purple-500', label: 'Completada' },
    error:        { color: 'bg-red-700', label: 'Error' },
  }
  const cfg = configs[state]
  return (
    <div className="flex items-center gap-2">
      <div className={`h-2.5 w-2.5 rounded-full ${cfg.color}`} aria-hidden="true" />
      <span className="text-xs text-gray-400">{cfg.label}</span>
    </div>
  )
}

function LoadingScreen({ message }: { message: string }) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gray-950 text-white">
      <div className="mb-4 h-10 w-10 animate-spin rounded-full border-4 border-blue-500 border-t-transparent" />
      <p className="text-sm text-gray-400">{message}</p>
    </div>
  )
}

function ErrorScreen({ message }: { message: string }) {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gray-950 px-4 text-center text-white">
      <p className="text-4xl">⚠️</p>
      <h1 className="mt-4 text-lg font-semibold">Ocurrió un error</h1>
      <p className="mt-2 text-sm text-gray-400">{message}</p>
    </div>
  )
}
