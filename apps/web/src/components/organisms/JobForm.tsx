'use client'

import { useState, useTransition } from 'react'
import { createJob } from '@/app/(dashboard)/jobs/actions'
import { Button } from '@/components/ui/button'

interface JobFormState {
  title: string
  description: string
  tech_stack: string
}

const inputClass =
  'w-full rounded-lg border border-input bg-card px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground ' +
  'focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/30 disabled:opacity-50 transition-shadow duration-150'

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
    if (error) { setValidationError(error); return }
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
        <div role="alert" className="rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
          {displayError}
        </div>
      )}

      <div className="flex flex-col gap-1.5">
        <label htmlFor="title" className="text-sm font-medium text-foreground">
          Título de la vacante
        </label>
        <input
          id="title" name="title" type="text"
          placeholder="Ej. Backend Engineer Senior"
          value={fields.title}
          onChange={(e) => setFields((p) => ({ ...p, title: e.target.value }))}
          disabled={isPending} required aria-label="Título"
          className={inputClass}
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="description" className="text-sm font-medium text-foreground">
          Descripción del puesto
        </label>
        <textarea
          id="description" name="description" rows={5}
          placeholder="Describe las responsabilidades y requisitos del cargo..."
          value={fields.description}
          onChange={(e) => setFields((p) => ({ ...p, description: e.target.value }))}
          disabled={isPending} required aria-label="Descripción"
          className={`${inputClass} resize-none`}
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="tech_stack" className="text-sm font-medium text-foreground">
          Stack tecnológico
        </label>
        <input
          id="tech_stack" name="tech_stack" type="text"
          placeholder="Ej. Python, FastAPI, PostgreSQL, Docker"
          value={fields.tech_stack}
          onChange={(e) => setFields((p) => ({ ...p, tech_stack: e.target.value }))}
          disabled={isPending} required aria-label="Stack tecnológico"
          className={inputClass}
        />
        <p className="text-xs text-muted-foreground">Separa las tecnologías con comas.</p>
      </div>

      <Button
        type="submit" variant="gradient" size="lg"
        disabled={isPending}
        aria-label={isPending ? 'Creando vacante' : 'Crear vacante'}
        className="w-full"
      >
        {isPending ? 'Creando...' : 'Crear vacante'}
      </Button>
    </form>
  )
}
