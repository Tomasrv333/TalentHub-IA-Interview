'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { Button } from '@/components/ui/button'

interface CandidateFormProps {
  jobId: string
  cvUrl: string
  cvText: string
}

const inputClass =
  'w-full rounded-lg border border-input bg-card px-3 py-2.5 text-sm text-foreground placeholder:text-muted-foreground ' +
  'focus:border-primary focus:outline-none focus:ring-1 focus:ring-primary/30 disabled:opacity-50 transition-shadow duration-150'

export default function CandidateForm({ jobId, cvUrl, cvText }: CandidateFormProps) {
  const router = useRouter()
  const [fullName, setFullName] = useState('')
  const [email, setEmail] = useState('')
  const [error, setError] = useState<string | null>(null)
  const [isPending, setIsPending] = useState(false)

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!fullName.trim()) { setError('El nombre es obligatorio.'); return }
    if (!email.trim()) { setError('El email es obligatorio.'); return }

    setIsPending(true)
    setError(null)

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000'
      const res = await fetch(`${apiUrl}/api/v1/candidates`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          job_posting_id: jobId,
          full_name: fullName.trim(),
          email: email.trim().toLowerCase(),
          cv_url: cvUrl || null,
          cv_text: cvText || null,
        }),
      })

      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        throw new Error(body?.errors?.[0] ?? 'Error al registrar tus datos.')
      }

      const body = await res.json()
      const candidateId: string = body.data.id
      router.push(`/apply/${jobId}/wait?candidateId=${candidateId}`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error inesperado.')
      setIsPending(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5">
      {error && (
        <div role="alert" className="rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
          {error}
        </div>
      )}

      <div className="flex flex-col gap-1.5">
        <label htmlFor="full_name" className="text-sm font-medium text-foreground">
          Nombre completo <span aria-hidden="true" className="text-destructive">*</span>
        </label>
        <input
          id="full_name" type="text"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          aria-label="Nombre completo" aria-required="true"
          placeholder="Ej: Juan Carlos Pérez"
          disabled={isPending}
          className={inputClass}
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="email" className="text-sm font-medium text-foreground">
          Correo electrónico <span aria-hidden="true" className="text-destructive">*</span>
        </label>
        <input
          id="email" type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          aria-label="Correo electrónico" aria-required="true"
          placeholder="juan@ejemplo.com"
          disabled={isPending}
          className={inputClass}
        />
      </div>

      <Button
        type="submit" variant="gradient" size="lg"
        disabled={isPending}
        aria-label="Iniciar entrevista"
        className="w-full"
      >
        {isPending ? 'Registrando...' : 'Iniciar Entrevista →'}
      </Button>
    </form>
  )
}
