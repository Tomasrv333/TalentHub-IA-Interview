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
  active: 'bg-green-100 text-green-700',
  closed: 'bg-red-100 text-red-700',
  archived: 'bg-gray-100 text-gray-600',
}

export default function JobsTable({ jobs: initialJobs }: JobsTableProps) {
  const [jobs, setJobs] = useState(initialJobs)
  const [isPending, startTransition] = useTransition()
  const [error, setError] = useState<string | null>(null)
  const [copiedId, setCopiedId] = useState<string | null>(null)

  function copyLink(job: JobItem) {
    const url = `${window.location.origin}/apply/${job.id}`
    navigator.clipboard.writeText(url).then(() => {
      setCopiedId(job.id)
      setTimeout(() => setCopiedId(null), 2000)
    })
  }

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
      <div className="rounded-lg border border-dashed border-gray-300 p-12 text-center">
        <p className="text-sm text-gray-500">No tienes vacantes aún.</p>
        <Link href="/jobs/new" className="mt-3 inline-block text-sm font-medium text-blue-600 hover:underline">
          Crear primera vacante →
        </Link>
      </div>
    )
  }

  return (
    <div className="flex flex-col gap-3">
      {error && (
        <div role="alert" className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}
      <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
        <table className="w-full text-sm">
          <thead className="border-b border-gray-200 bg-gray-50">
            <tr>
              <th className="px-4 py-3 text-left font-medium text-gray-600">Título</th>
              <th className="px-4 py-3 text-left font-medium text-gray-600">Stack</th>
              <th className="px-4 py-3 text-left font-medium text-gray-600">Estado</th>
              <th className="px-4 py-3 text-left font-medium text-gray-600">Fecha</th>
              <th className="px-4 py-3 text-right font-medium text-gray-600">Acciones</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {jobs.map((job) => (
              <tr key={job.id} className="hover:bg-gray-50 transition-colors">
                <td className="px-4 py-3 font-medium text-gray-900">{job.title}</td>
                <td className="px-4 py-3 text-gray-500 max-w-[200px] truncate">{job.tech_stack}</td>
                <td className="px-4 py-3">
                  <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-medium ${STATUS_COLOR[job.status] ?? 'bg-gray-100 text-gray-600'}`}>
                    {STATUS_LABEL[job.status] ?? job.status}
                  </span>
                </td>
                <td className="px-4 py-3 text-gray-500">
                  {new Date(job.created_at).toLocaleDateString('es-CO', { day: '2-digit', month: 'short', year: 'numeric' })}
                </td>
                <td className="px-4 py-3">
                  <div className="flex items-center justify-end gap-2">
                    {job.status === 'active' && (
                      <button
                        onClick={() => copyLink(job)}
                        aria-label={`Copiar enlace público de ${job.title}`}
                        title="Copiar enlace para candidatos"
                        className="rounded px-2 py-1 text-xs font-medium text-green-600 hover:bg-green-50 transition-colors"
                      >
                        {copiedId === job.id ? '✓ Copiado' : '🔗 Enlace'}
                      </button>
                    )}
                    {job.status !== 'closed' && (
                      <Link
                        href={`/jobs/${job.id}/edit`}
                        aria-label={`Editar vacante ${job.title}`}
                        className="rounded px-2 py-1 text-xs font-medium text-blue-600 hover:bg-blue-50 transition-colors"
                      >
                        Editar
                      </Link>
                    )}
                    <button
                      onClick={() => toggleStatus(job)}
                      disabled={isPending}
                      aria-label={job.status === 'active' ? `Cerrar vacante ${job.title}` : `Reactivar vacante ${job.title}`}
                      className="rounded px-2 py-1 text-xs font-medium text-gray-600 hover:bg-gray-100 transition-colors disabled:opacity-50"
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
