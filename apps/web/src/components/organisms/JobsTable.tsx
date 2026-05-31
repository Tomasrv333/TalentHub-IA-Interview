'use client'

import Link from 'next/link'
import { useState, useTransition } from 'react'
import { changeJobStatus, type JobItem } from '@/app/(dashboard)/jobs/actions'

interface JobsTableProps {
  jobs: JobItem[]
}

const STATUS_LABEL: Record<string, string> = {
  active: 'Activa',
  closed: 'Cerrada',
  archived: 'Archivada',
}

const STATUS_COLOR: Record<string, string> = {
  active:   'bg-green-500/15 text-green-600 dark:text-green-400 ring-1 ring-green-500/30',
  closed:   'bg-destructive/10 text-destructive ring-1 ring-destructive/20',
  archived: 'bg-muted text-muted-foreground ring-1 ring-border',
}

export default function JobsTable({ jobs: initialJobs }: JobsTableProps) {
  const [jobs, setJobs] = useState(initialJobs)
  const [isPending, startTransition] = useTransition()
  const [error, setError] = useState<string | null>(null)

  function toggleStatus(job: JobItem) {
    const next = job.status === 'active' ? 'closed' : 'active'
    startTransition(async () => {
      try {
        await changeJobStatus(job.id, next)
        setJobs((prev) => prev.map((j) => j.id === job.id ? { ...j, status: next } : j))
        setError(null)
      } catch (err) {
        setError(err instanceof Error ? err.message : 'Error inesperado.')
      }
    })
  }

  if (jobs.length === 0) {
    return (
      <div className="rounded-xl border border-dashed border-border p-12 text-center">
        <p className="text-sm text-muted-foreground">No tienes vacantes aún.</p>
        <Link
          href="/jobs/new"
          className="mt-3 inline-block text-sm font-medium text-primary hover:underline"
        >
          Crear primera vacante →
        </Link>
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-3">
      {error && (
        <div role="alert" className="rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
          {error}
        </div>
      )}
      <div className="overflow-hidden rounded-xl border border-border bg-card shadow-sm">
        <table className="w-full text-sm">
          <thead className="border-b border-border bg-muted/40">
            <tr>
              <th className="px-4 py-3 text-left font-medium text-muted-foreground">Título</th>
              <th className="px-4 py-3 text-left font-medium text-muted-foreground">Stack</th>
              <th className="px-4 py-3 text-left font-medium text-muted-foreground">Estado</th>
              <th className="px-4 py-3 text-left font-medium text-muted-foreground">Fecha</th>
              <th className="px-4 py-3 text-right font-medium text-muted-foreground">Acciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-border/50">
            {jobs.map((job) => (
              <tr key={job.id} className="transition-colors duration-150 hover:bg-muted/40">
                <td className="px-4 py-3 font-medium text-foreground">{job.title}</td>
                <td className="px-4 py-3 max-w-[200px] truncate text-muted-foreground">{job.tech_stack}</td>
                <td className="px-4 py-3">
                  <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${STATUS_COLOR[job.status] ?? STATUS_COLOR.archived}`}>
                    {STATUS_LABEL[job.status] ?? job.status}
                  </span>
                </td>
                <td className="px-4 py-3 text-muted-foreground">
                  {new Date(job.created_at).toLocaleDateString('es-CO', { day: '2-digit', month: 'short', year: 'numeric' })}
                </td>
                <td className="px-4 py-3">
                  <div className="flex items-center justify-end gap-2">
                    <Link
                      href={`/jobs/${job.id}/candidates`}
                      aria-label={`Ver candidatos de ${job.title}`}
                      className="rounded-md px-2 py-1 text-xs font-medium text-accent hover:bg-primary/8 transition-colors"
                    >
                      Candidatos
                    </Link>
                    {job.status !== 'closed' && (
                      <Link
                        href={`/jobs/${job.id}/edit`}
                        aria-label={`Editar vacante ${job.title}`}
                        className="rounded-md px-2 py-1 text-xs font-medium text-primary hover:bg-primary/8 transition-colors"
                      >
                        Editar
                      </Link>
                    )}
                    <button
                      onClick={() => toggleStatus(job)}
                      disabled={isPending}
                      aria-label={job.status === 'active' ? `Cerrar vacante ${job.title}` : `Reactivar vacante ${job.title}`}
                      className="rounded-md px-2 py-1 text-xs font-medium text-muted-foreground hover:bg-muted hover:text-foreground transition-colors disabled:opacity-50"
                    >
                      {job.status === 'active' ? 'Cerrar' : 'Reactivar'}
                    </button>
                  </div>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
