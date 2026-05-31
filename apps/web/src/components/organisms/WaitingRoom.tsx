'use client'

import { useEffect, useRef, useState } from 'react'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'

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
    if (animFrameRef.current) cancelAnimationFrame(animFrameRef.current)
    streamRef.current?.getTracks().forEach((t) => t.stop())
    router.push(`/apply/${jobId}/interview?candidateId=${candidateId}`)
  }

  const canStart = permission === 'granted' && setupStatus === 'setup'

  return (
    <div className="min-h-screen bg-background px-4 py-12">
      <div className="mx-auto max-w-lg">
        {/* Progress steps */}
        <div className="mb-8 flex items-center justify-center gap-2 text-xs text-muted-foreground">
          <span className="text-green-500 dark:text-green-400">✓ 1. CV</span>
          <span>→</span>
          <span className="text-green-500 dark:text-green-400">✓ 2. Datos</span>
          <span>→</span>
          <span className="font-semibold text-primary">3. Verificación</span>
          <span>→</span>
          <span>4. Entrevista</span>
        </div>

        <div className="rounded-2xl border border-border bg-card p-8 shadow-sm border-diffused">
          <h1 className="text-xl font-bold text-foreground">Verifica tu micrófono</h1>
          <p className="mt-2 text-sm text-muted-foreground">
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

          {/* Mic test */}
          <div className="mt-8">
            {permission === 'idle' && (
              <button
                onClick={requestMicrophone}
                aria-label="Probar micrófono"
                className="w-full rounded-xl border-2 border-dashed border-primary/40 bg-primary/5 px-6 py-4 text-sm font-medium text-primary transition-colors hover:border-primary/60 hover:bg-primary/8 focus:outline-none focus:ring-2 focus:ring-ring/50"
              >
                🎤 Probar micrófono
              </button>
            )}

            {permission === 'requesting' && (
              <div className="rounded-lg border border-yellow-500/30 bg-yellow-500/10 px-4 py-3 text-sm text-yellow-600 dark:text-yellow-400">
                Esperando permiso del navegador...
              </div>
            )}

            {permission === 'denied' && (
              <div role="alert" className="rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
                <p className="font-semibold">Permiso denegado</p>
                <p className="mt-1">Habilita el micrófono en la configuración de tu navegador y recarga la página.</p>
              </div>
            )}

            {permission === 'granted' && (
              <div className="space-y-3">
                <p className="text-sm font-medium text-green-600 dark:text-green-400">
                  ✓ Micrófono detectado — habla para probar
                </p>
                <div
                  role="meter"
                  aria-label="Nivel de volumen del micrófono"
                  aria-valuenow={volume}
                  aria-valuemin={0}
                  aria-valuemax={100}
                  className="h-4 overflow-hidden rounded-full bg-muted"
                >
                  <div
                    className="h-full rounded-full bg-green-500 transition-all duration-75"
                    style={{ width: `${volume}%` }}
                  />
                </div>
                <div className="flex justify-between text-xs text-muted-foreground">
                  <span>Silencio</span>
                  <span>Volumen: {volume}%</span>
                  <span>Alto</span>
                </div>
              </div>
            )}
          </div>

          <Button
            onClick={handleStart}
            disabled={!canStart}
            variant="gradient" size="lg"
            aria-label="Iniciar entrevista"
            className="mt-8 w-full"
          >
            {setupStatus === 'starting' ? 'Iniciando...' : 'Comenzar Entrevista →'}
          </Button>

          {!canStart && permission !== 'denied' && (
            <p className="mt-2 text-center text-xs text-muted-foreground">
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
        className={[
          'flex h-6 w-6 shrink-0 items-center justify-center rounded-full text-xs font-bold',
          done
            ? 'bg-green-500/15 text-green-600 dark:text-green-400'
            : pending
            ? 'bg-yellow-500/15 text-yellow-600 dark:text-yellow-400'
            : 'bg-muted text-muted-foreground',
        ].join(' ')}
      >
        {done ? '✓' : pending ? '…' : '○'}
      </span>
      <span className={done ? 'text-foreground/80' : 'text-muted-foreground'}>{text}</span>
    </li>
  )
}
