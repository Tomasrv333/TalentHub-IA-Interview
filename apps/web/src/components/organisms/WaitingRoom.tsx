'use client'

import { useEffect, useRef, useState } from 'react'
import { useRouter } from 'next/navigation'

type PermissionStatus = 'idle' | 'requesting' | 'granted' | 'denied'
type SetupStatus = 'setup' | 'ready' | 'starting'

interface WaitingRoomProps {
  jobId: string
  candidateId: string
}

export default function WaitingRoom({ jobId, candidateId }: WaitingRoomProps) {
  const router = useRouter()
  const [permission, setPermission] = useState<PermissionStatus>('idle')
  const [volume, setVolume] = useState(0)
  const [setupStatus, setSetupStatus] = useState<SetupStatus>('setup')
  const streamRef = useRef<MediaStream | null>(null)
  const animFrameRef = useRef<number | null>(null)
  const analyserRef = useRef<AnalyserNode | null>(null)

  // Limpieza al desmontar
  useEffect(() => {
    return () => {
      if (animFrameRef.current) cancelAnimationFrame(animFrameRef.current)
      streamRef.current?.getTracks().forEach((t) => t.stop())
    }
  }, [])

  async function requestMicrophone() {
    setPermission('requesting')
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true })
      streamRef.current = stream
      setPermission('granted')

      // Visualizador de volumen via Web Audio API — AC11.2
      const ctx = new AudioContext()
      const source = ctx.createMediaStreamSource(stream)
      const analyser = ctx.createAnalyser()
      analyser.fftSize = 256
      source.connect(analyser)
      analyserRef.current = analyser

      const data = new Uint8Array(analyser.frequencyBinCount)
      function tick() {
        analyser.getByteFrequencyData(data)
        const avg = data.reduce((a, b) => a + b, 0) / data.length
        setVolume(Math.min(100, Math.round(avg * 2)))
        animFrameRef.current = requestAnimationFrame(tick)
      }
      tick()
    } catch {
      setPermission('denied')
    }
  }

  function handleStart() {
    setSetupStatus('starting')
    // Detiene el stream de prueba antes de entrar a la entrevista
    if (animFrameRef.current) cancelAnimationFrame(animFrameRef.current)
    streamRef.current?.getTracks().forEach((t) => t.stop())
    router.push(`/apply/${jobId}/interview?candidateId=${candidateId}`)
  }

  const canStart = permission === 'granted' && setupStatus === 'setup'

  return (
    <div className="min-h-screen bg-gray-50 px-4 py-12">
      <div className="mx-auto max-w-lg">
        {/* Progreso */}
        <div className="mb-8 flex items-center justify-center gap-2 text-xs text-gray-400">
          <span className="text-green-600">✓ 1. CV</span>
          <span>→</span>
          <span className="text-green-600">✓ 2. Datos</span>
          <span>→</span>
          <span className="font-semibold text-blue-600">3. Verificación</span>
          <span>→</span>
          <span>4. Entrevista</span>
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-8 shadow-sm">
          <h1 className="text-xl font-bold text-gray-900">Verifica tu micrófono</h1>
          <p className="mt-2 text-sm text-gray-500">
            Antes de comenzar necesitamos confirmar que tu micrófono funciona correctamente.
          </p>

          {/* Checklist */}
          <ul className="mt-6 space-y-3">
            <CheckItem done={true} text="CV subido correctamente" />
            <CheckItem done={true} text="Datos de contacto registrados" />
            <CheckItem
              done={permission === 'granted'}
              pending={permission === 'requesting'}
              text="Permiso de micrófono"
            />
          </ul>

          {/* Prueba de micrófono */}
          <div className="mt-8">
            {permission === 'idle' && (
              <button
                onClick={requestMicrophone}
                aria-label="Probar micrófono"
                className="w-full rounded-lg border-2 border-dashed border-blue-300 bg-blue-50 px-6 py-4 text-sm font-medium text-blue-700 transition-colors hover:border-blue-400 hover:bg-blue-100 focus:outline-none focus:ring-2 focus:ring-blue-500"
              >
                🎤 Probar micrófono
              </button>
            )}

            {permission === 'requesting' && (
              <div className="rounded-lg bg-yellow-50 px-4 py-3 text-sm text-yellow-700">
                Esperando permiso del navegador...
              </div>
            )}

            {/* AC11.1 — bloqueado si no hay permiso */}
            {permission === 'denied' && (
              <div role="alert" className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
                <p className="font-semibold">Permiso denegado</p>
                <p className="mt-1">Habilita el micrófono en la configuración de tu navegador y recarga la página.</p>
              </div>
            )}

            {/* AC11.2 — visualizador de volumen */}
            {permission === 'granted' && (
              <div className="space-y-3">
                <p className="text-sm font-medium text-green-700">
                  ✓ Micrófono detectado — habla para probar
                </p>
                <div
                  role="meter"
                  aria-label="Nivel de volumen del micrófono"
                  aria-valuenow={volume}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  className="h-4 overflow-hidden rounded-full bg-gray-100"
                >
                  <div
                    className="h-full rounded-full bg-green-500 transition-all duration-75"
                    style={{ width: `${volume}%` }}
                  />
                </div>
                <div className="flex justify-between text-xs text-gray-400">
                  <span>Silencio</span>
                  <span>Volumen: {volume}%</span>
                  <span>Alto</span>
                </div>
              </div>
            )}
          </div>

          {/* Botón iniciar — AC11.1 deshabilitado sin permiso */}
          <button
            onClick={handleStart}
            disabled={!canStart}
            aria-label="Iniciar entrevista"
            className="mt-8 w-full rounded-lg bg-blue-600 px-6 py-3.5 text-sm font-semibold text-white transition-colors hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-40"
          >
            {setupStatus === 'starting' ? 'Iniciando...' : 'Comenzar Entrevista →'}
          </button>

          {!canStart && permission !== 'denied' && (
            <p className="mt-2 text-center text-xs text-gray-400">
              Prueba el micrófono antes de continuar
            </p>
          )}
        </div>
      </div>
    </div>
  )
}

function CheckItem({
  done,
  pending,
  text,
}: {
  done: boolean
  pending?: boolean
  text: string
}) {
  return (
    <li className="flex items-center gap-3 text-sm">
      <span
        aria-hidden="true"
        className={`flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-full text-xs font-bold
          ${done ? 'bg-green-100 text-green-600' : pending ? 'bg-yellow-100 text-yellow-600' : 'bg-gray-100 text-gray-400'}`}
      >
        {done ? '✓' : pending ? '…' : '○'}
      </span>
      <span className={done ? 'text-gray-700' : 'text-gray-400'}>{text}</span>
    </li>
  )
}
