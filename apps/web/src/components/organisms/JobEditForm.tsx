'use client'

import { useState, useTransition } from 'react'
import { updateJob } from '@/app/(dashboard)/jobs/actions'
import type { JobItem } from '@/app/(dashboard)/jobs/actions'

interface JobEditFormProps {
  job: JobItem
}

export default function JobEditForm({ job }: JobEditFormProps) {
  const [isPending, startTransition] = useTransition()
  const [fields, setFields] = useState({
    title: job.title,
    description: job.description,
    tech_stack: job.tech_stack,
  })
  const [error, setError] = useState<string | null>(null)

  function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    if (!fields.title.trim()) { setError('El título es obligatorio.'); return }
    if (!fields.description.trim()) { setError('La descripción es obligatoria.'); return }
    if (!fields.tech_stack.trim()) { setError('El stack tecnológico es obligatorio.'); return }
    setError(null)

    startTransition(async () => {
      try {
        await updateJob(job.id, {
          title: fields.title.trim(),
          description: fields.description.trim(),
          tech_stack: fields.tech_stack.trim(),
        })
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Error inesperado.')
      }
    })
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-6 max-w-2xl" noValidate>
      {error && (
        <div role="alert" className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      <div className="flex flex-col gap-1.5">
        <label htmlFor="title" className="text-sm font-medium text-gray-700">Título de la vacante</label>
        <input
          id="title" type="text"
          value={fields.title}
          onChange={(e) => setFields((p) => ({ ...p, title: e.target.value }))}
          disabled={isPending} required aria-label="Título"
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="description" className="text-sm font-medium text-gray-700">Descripción del puesto</label>
        <textarea
          id="description" rows={5}
          value={fields.description}
          onChange={(e) => setFields((p) => ({ ...p, description: e.target.value }))}
          disabled={isPending} required aria-label="Descripción"
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 resize-none"
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="tech_stack" className="text-sm font-medium text-gray-700">Stack tecnológico</label>
        <input
          id="tech_stack" type="text"
          value={fields.tech_stack}
          onChange={(e) => setFields((p) => ({ ...p, tech_stack: e.target.value }))}
          disabled={isPending} required aria-label="Stack tecnológico"
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
        />
        <p className="text-xs text-gray-500">Separa las tecnologías con comas.</p>
      </div>

      <div className="flex items-center gap-3">
        <button
          type="submit" disabled={isPending} aria-label={isPending ? 'Guardando cambios' : 'Guardar cambios'}
          className="rounded-md bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-50"
        >
          {isPending ? 'Guardando...' : 'Guardar cambios'}
        </button>
        <a href="/dashboard" className="text-sm text-gray-500 hover:text-gray-700 transition-colors">
          Cancelar
        </a>
      </div>
    </form>
  )
}
