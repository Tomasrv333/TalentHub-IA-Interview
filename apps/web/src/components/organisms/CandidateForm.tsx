'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'

interface CandidateFormProps {
  jobId: string
  cvUrl: string
  cvText: string
}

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
      // AC10.2 — redirige a sala de espera
      router.push(`/apply/${jobId}/wait?candidateId=${candidateId}`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error inesperado.')
      setIsPending(false)
    }
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5">
      {error && (
        <div role="alert" className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="flex flex-col gap-1.5">
        <label htmlFor="full_name" className="text-sm font-medium text-gray-700">
          Nombre completo <span aria-hidden="true" className="text-red-500">*</span>
        </label>
        <input
          id="full_name"
          type="text"
          value={fullName}
          onChange={(e) => setFullName(e.target.value)}
          aria-label="Nombre completo"
          aria-required="true"
          placeholder="Ej: Juan Carlos Pérez"
          disabled={isPending}
          className="rounded-lg border border-gray-300 px-3 py-2.5 text-sm text-gray-900 placeholder-gray-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 disabled:opacity-50"
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="email" className="text-sm font-medium text-gray-700">
          Correo electrónico <span aria-hidden="true" className="text-red-500">*</span>
        </label>
        <input
          id="email"
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          aria-label="Correo electrónico"
          aria-required="true"
          placeholder="juan@ejemplo.com"
          disabled={isPending}
          className="rounded-lg border border-gray-300 px-3 py-2.5 text-sm text-gray-900 placeholder-gray-400 focus:border-blue-500 focus:outline-none focus:ring-1 focus:ring-blue-500 disabled:opacity-50"
        />
      </div>

      <button
        type="submit"
        disabled={isPending}
        aria-label="Iniciar entrevista"
        className="w-full rounded-lg bg-blue-600 px-6 py-3 text-sm font-semibold text-white transition-colors hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-40"
      >
        {isPending ? 'Registrando...' : 'Iniciar Entrevista →'}
      </button>
    </form>
  )
}
