import Link from 'next/link'
import { createClient } from '@/lib/supabase/server'
import { notFound } from 'next/navigation'

interface ReportPageProps {
  params: Promise<{ id: string; candidateId: string }>
  searchParams: Promise<{ session?: string }>
}

interface Report {
  id: string
  score: number
  pros: string
  cons: string
  verdict: string
  generated_at: string
}

async function fetchOrGenerateReport(sessionId: string, token: string): Promise<Report | null> {
  const apiUrl = process.env.API_URL ?? 'http://localhost:8000'

  // Intenta generar si no existe (idempotente gracias al UNIQUE constraint)
  const gen = await fetch(`${apiUrl}/api/v1/interview/sessions/${sessionId}/report`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    cache: 'no-store',
  })
  if (gen.ok) {
    const body = await gen.json()
    return body?.data ?? null
  }
  return null
}

function scoreColor(score: number) {
  if (score >= 75) return 'text-green-600'
  if (score >= 50) return 'text-yellow-600'
  return 'text-red-600'
}

export default async function ReportPage({ params, searchParams }: ReportPageProps) {
  const { id: jobId, candidateId } = await params
  const { session: sessionId } = await searchParams
  if (!sessionId) notFound()

  const supabase = await createClient()
  const { data: { session } } = await supabase.auth.getSession()
  const token = session?.access_token ?? ''

  const report = await fetchOrGenerateReport(sessionId, token)
  if (!report) notFound()

  const prosItems = report.pros.split(';').map(s => s.trim()).filter(Boolean)
  const consItems = report.cons.split(';').map(s => s.trim()).filter(Boolean)

  return (
    <div className="flex flex-col gap-6 max-w-2xl">
      <div>
        <Link href={`/jobs/${jobId}/candidates`} className="text-sm text-gray-500 hover:text-gray-700">
          ← Candidatos
        </Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900">Reporte de evaluación</h1>
      </div>

      {/* Score principal */}
      <div className="rounded-xl border border-gray-200 bg-white p-6 text-center shadow-sm">
        <p className="text-sm font-medium text-gray-500">Puntuación final</p>
        <p className={`mt-2 text-6xl font-bold ${scoreColor(report.score)}`}>{report.score}</p>
        <p className="mt-1 text-sm text-gray-400">de 100 puntos</p>
        <span className="mt-3 inline-block rounded-full bg-gray-100 px-4 py-1 text-sm font-medium text-gray-700">
          {report.verdict}
        </span>
      </div>

      {/* Pros y Contras */}
      <div className="grid grid-cols-2 gap-4">
        <div className="rounded-xl border border-green-200 bg-green-50 p-5">
          <h2 className="mb-3 text-sm font-semibold text-green-800">Fortalezas</h2>
          <ul className="space-y-2">
            {prosItems.map((p, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-green-700">
                <span className="mt-0.5 text-green-500">✓</span>{p}
              </li>
            ))}
          </ul>
        </div>
        <div className="rounded-xl border border-red-200 bg-red-50 p-5">
          <h2 className="mb-3 text-sm font-semibold text-red-800">Áreas de mejora</h2>
          <ul className="space-y-2">
            {consItems.map((c, i) => (
              <li key={i} className="flex items-start gap-2 text-sm text-red-700">
                <span className="mt-0.5 text-red-400">✗</span>{c}
              </li>
            ))}
          </ul>
        </div>
      </div>

      {/* Links */}
      <div className="flex gap-3">
        <Link
          href={`/jobs/${jobId}/candidates/${candidateId}/transcript?session=${sessionId}`}
          className="rounded-lg border border-gray-200 px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 transition-colors"
        >
          Ver transcripción completa →
        </Link>
      </div>

      <p className="text-xs text-gray-400">
        Generado el {new Date(report.generated_at).toLocaleString('es-CO')}
      </p>
    </div>
  )
}
