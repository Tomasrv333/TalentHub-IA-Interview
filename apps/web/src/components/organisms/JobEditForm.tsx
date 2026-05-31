'use client'

import { useState, useTransition } from 'react'
import { updateJob } from '@/app/(dashboard)/jobs/actions'
import type { JobItem } from '@/app/(dashboard)/jobs/actions'
import { Button } from '@/components/ui/button'

interface JobEditFormProps {
  job: JobItem
}

const inputClass =
  'w-full rounded-lg border border-input bg-card px-3 py-2 text-sm text-foreground placeholder:text-muted-foreground ' +
  'focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/30 disabled:opacity-50 transition-shadow duration-150'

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
        <div role="alert" className="rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
          {error}
        </div>
      )}

      <div className="flex flex-col gap-1.5">
        <label htmlFor="title" className="text-sm font-medium text-foreground">Título de la vacante</label>
        <input
          id="title" type="text"
          value={fields.title}
          onChange={(e) => setFields((p) => ({ ...p, title: e.target.value }))}
          disabled={isPending} required aria-label="Título"
          className={inputClass}
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="description" className="text-sm font-medium text-foreground">Descripción del puesto</label>
        <textarea
          id="description" rows={5}
          value={fields.description}
          onChange={(e) => setFields((p) => ({ ...p, description: e.target.value }))}
          disabled={isPending} required aria-label="Descripción"
          className={`${inputClass} resize-none`}
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="tech_stack" className="text-sm font-medium text-foreground">Stack tecnológico</label>
        <input
          id="tech_stack" type="text"
          value={fields.tech_stack}
          onChange={(e) => setFields((p) => ({ ...p, tech_stack: e.target.value }))}
          disabled={isPending} required aria-label="Stack tecnológico"
          className={inputClass}
        />
        <p className="text-xs text-muted-foreground">Separa las tecnologías con comas.</p>
      </div>

      <div className="flex items-center gap-3">
        <Button
          type="submit" variant="gradient"
          disabled={isPending}
          aria-label={isPending ? 'Guardando cambios' : 'Guardar cambios'}
        >
          {isPending ? 'Guardando...' : 'Guardar cambios'}
        </Button>
        <a href="/dashboard" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
          Cancelar
        </a>
      </div>
    </form>
  )
}
