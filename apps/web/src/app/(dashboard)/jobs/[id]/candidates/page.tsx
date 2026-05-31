import Link from 'next/link'
import { createClient } from '@/lib/supabase/server'
import { getJobs } from '@/app/(dashboard)/jobs/actions'

interface CandidatesPageProps {
  params: Promise<{ id: string }>
}

interface CandidateWithScore {
  id: string
  full_name: string
  email: string
  applied_at: string
  score: number | null
  verdict: string | null
  session_id: string | null
}

async function fetchCandidates(jobId: string, token: string): Promise<CandidateWithScore[]> {
  const apiUrl = process.env.API_URL ?? 'http://localhost:8000'
  try {
    const res = await fetch(`${apiUrl}/api/v1/candidates/by-job/${jobId}`, {
      headers: { Authorization: `Bearer ${token}` },
      cache: 'no-store',
    })
    if (!res.ok) return []
    const body = await res.json()
    return body?.data ?? []
  } catch {
    return []
  }
}

function scoreColor(score: number | null): string {
  if (score === null) return 'bg-gray-100 text-gray-500'
  if (score >= 75) return 'bg-green-100 text-green-700'
  if (score >= 50) return 'bg-yellow-100 text-yellow-700'
  return 'bg-red-100 text-red-700'
}

export default async function CandidatesPage({ params }: CandidatesPageProps) {
  const { id: jobId } = await params
  const supabase = await createClient()
  const { data: { session } } = await supabase.auth.getSession()
  const token = session?.access_token ?? ''

  const candidates = await fetchCandidates(jobId, token)

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <Link href="/dashboard" className="text-sm text-gray-500 hover:text-gray-700">
            ← Dashboard
          </Link>
          <h1 className="mt-1 text-2xl font-bold text-gray-900">Candidatos evaluados</h1>
        </div>
      </div>

      {candidates.length === 0 ? (
        <div className="rounded-lg border border-dashed border-gray-300 p-12 text-center">
          <p className="text-sm text-gray-500">No hay candidatos aún para esta vacante.</p>
        </div>
      ) : (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
          <table className="w-full text-sm">
            <thead className="border-b border-gray-200 bg-gray-50">
              <tr>
                <th className="px-4 py-3 text-left font-medium text-gray-600">Candidato</th>
                <th className="px-4 py-3 text-left font-medium text-gray-600">Email</th>
                <th className="px-4 py-3 text-left font-medium text-gray-600">Score</th>
                <th className="px-4 py-3 text-left font-medium text-gray-600">Veredicto</th>
                <th className="px-4 py-3 text-left font-medium text-gray-600">Aplicó</th>
                <th className="px-4 py-3 text-right font-medium text-gray-600">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {candidates.map((c) => (
                <tr key={c.id} className="hover:bg-gray-50 transition-colors">
                  <td className="px-4 py-3 font-medium text-gray-900">{c.full_name}</td>
                  <td className="px-4 py-3 text-gray-500">{c.email}</td>
                  <td className="px-4 py-3">
                    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-bold ${scoreColor(c.score)}`}>
                      {c.score !== null ? `${c.score}/100` : '—'}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-gray-600 text-xs">{c.verdict ?? '—'}</td>
                  <td className="px-4 py-3 text-gray-500">
                    {new Date(c.applied_at).toLocaleDateString('es-CO', { day: '2-digit', month: 'short' })}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center justify-end gap-2">
                      {c.session_id && (
                        <>
                          <Link
                            href={`/jobs/${jobId}/candidates/${c.id}/report?session=${c.session_id}`}
                            className="rounded px-2 py-1 text-xs font-medium text-blue-600 hover:bg-blue-50 transition-colors"
                          >
                            Reporte
                          </Link>
                          <Link
                            href={`/jobs/${jobId}/candidates/${c.id}/transcript?session=${c.session_id}`}
                            className="rounded px-2 py-1 text-xs font-medium text-gray-600 hover:bg-gray-100 transition-colors"
                          >
                            Transcripción
                          </Link>
                        </>
                      )}
                    </div>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
