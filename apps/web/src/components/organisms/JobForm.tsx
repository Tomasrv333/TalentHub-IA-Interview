'use client'

import { useState, useTransition } from 'react'
import { createJob } from '@/app/(dashboard)/jobs/actions'

interface JobFormState {
  title: string
  description: string
  tech_stack: string
}

export default function JobForm() {
  const [isPending, startTransition] = useTransition()
  const [fields, setFields] = useState<JobFormState>({ title: '', description: '', tech_stack: '' })
  const [validationError, setValidationError] = useState<string | null>(null)
  const [serverError, setServerError] = useState<string | null>(null)

  function validate(): string | null {
    if (!fields.title.trim()) return 'El título es obligatorio.'
    if (!fields.description.trim()) return 'La descripción es obligatoria.'
    if (!fields.tech_stack.trim()) return 'El stack tecnológico es obligatorio.'
    return null
  }

  function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const error = validate()
    if (error) {
      setValidationError(error)
      return
    }
    setValidationError(null)
    setServerError(null)

    startTransition(async () => {
      try {
        await createJob({
          title: fields.title.trim(),
          description: fields.description.trim(),
          tech_stack: fields.tech_stack.trim(),
        })
      } catch (err) {
        setServerError(err instanceof Error ? err.message : 'Error inesperado.')
      }
    })
  }

  const displayError = validationError ?? serverError

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-6 max-w-2xl" noValidate>
      {displayError && (
        <div role="alert" className="rounded-md bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
          {displayError}
        </div>
      )}

      <div className="flex flex-col gap-1.5">
        <label htmlFor="title" className="text-sm font-medium text-gray-700">
          Título de la vacante
        </label>
        <input
          id="title"
          name="title"
          type="text"
          placeholder="Ej. Backend Engineer Senior"
          value={fields.title}
          onChange={(e) => setFields((p) => ({ ...p, title: e.target.value }))}
          disabled={isPending}
          required
          aria-label="Título"
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="description" className="text-sm font-medium text-gray-700">
          Descripción del puesto
        </label>
        <textarea
          id="description"
          name="description"
          rows={5}
          placeholder="Describe las responsabilidades y requisitos del cargo..."
          value={fields.description}
          onChange={(e) => setFields((p) => ({ ...p, description: e.target.value }))}
          disabled={isPending}
          required
          aria-label="Descripción"
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50 resize-none"
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="tech_stack" className="text-sm font-medium text-gray-700">
          Stack tecnológico
        </label>
        <input
          id="tech_stack"
          name="tech_stack"
          type="text"
          placeholder="Ej. Python, FastAPI, PostgreSQL, Docker"
          value={fields.tech_stack}
          onChange={(e) => setFields((p) => ({ ...p, tech_stack: e.target.value }))}
          disabled={isPending}
          required
          aria-label="Stack tecnológico"
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
        />
        <p className="text-xs text-gray-500">Separa las tecnologías con comas.</p>
      </div>

      <button
        type="submit"
        disabled={isPending}
        aria-label={isPending ? 'Creando vacante' : 'Crear vacante'}
        className="w-full rounded-md bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 active:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {isPending ? 'Creando...' : 'Crear vacante'}
      </button>
    </form>
  )
}
