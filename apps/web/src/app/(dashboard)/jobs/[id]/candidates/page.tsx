import Link from 'next/link'
import { createClient } from '@/lib/supabase/server'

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
  if (score === null) return 'bg-muted text-muted-foreground'
  if (score >= 75)    return 'bg-green-500/15 text-green-600 dark:text-green-400 ring-1 ring-green-500/30'
  if (score >= 50)    return 'bg-yellow-500/15 text-yellow-600 dark:text-yellow-400 ring-1 ring-yellow-500/30'
  return 'bg-destructive/10 text-destructive ring-1 ring-destructive/20'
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
          <Link href="/dashboard" className="text-sm text-muted-foreground hover:text-foreground transition-colors">
            ← Dashboard
          </Link>
          <h1 className="mt-1 text-2xl font-bold text-foreground">Candidatos evaluados</h1>
        </div>
      </div>

      {candidates.length === 0 ? (
        <div className="rounded-xl border border-dashed border-border p-12 text-center">
          <p className="text-sm text-muted-foreground">No hay candidatos aún para esta vacante.</p>
        </div>
      ) : (
        <div className="overflow-hidden rounded-xl border border-border bg-card shadow-sm">
          <table className="w-full text-sm">
            <thead className="border-b border-border bg-muted/40">
              <tr>
                <th className="px-4 py-3 text-left font-medium text-muted-foreground">Candidato</th>
                <th className="px-4 py-3 text-left font-medium text-muted-foreground">Email</th>
                <th className="px-4 py-3 text-left font-medium text-muted-foreground">Score</th>
                <th className="px-4 py-3 text-left font-medium text-muted-foreground">Veredicto</th>
                <th className="px-4 py-3 text-left font-medium text-muted-foreground">Aplicó</th>
                <th className="px-4 py-3 text-right font-medium text-muted-foreground">Acciones</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-border/50">
              {candidates.map((c) => (
                <tr key={c.id} className="transition-colors duration-150 hover:bg-muted/40">
                  <td className="px-4 py-3 font-medium text-foreground">{c.full_name}</td>
                  <td className="px-4 py-3 text-muted-foreground">{c.email}</td>
                  <td className="px-4 py-3">
                    <span className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-bold ${scoreColor(c.score)}`}>
                      {c.score !== null ? `${c.score}/100` : '—'}
                    </span>
                  </td>
                  <td className="px-4 py-3 text-xs text-muted-foreground">{c.verdict ?? '—'}</td>
                  <td className="px-4 py-3 text-muted-foreground">
                    {new Date(c.applied_at).toLocaleDateString('es-CO', { day: '2-digit', month: 'short' })}
                  </td>
                  <td className="px-4 py-3">
                    <div className="flex items-center justify-end gap-2">
                      {c.session_id && (
                        <>
                          <Link
                            href={`/jobs/${jobId}/candidates/${c.id}/report?session=${c.session_id}`}
                            className="rounded-md px-2 py-1 text-xs font-medium text-primary hover:bg-primary/8 transition-colors"
                          >
                            Reporte
                          </Link>
                          <Link
                            href={`/jobs/${jobId}/candidates/${c.id}/transcript?session=${c.session_id}`}
                            className="rounded-md px-2 py-1 text-xs font-medium text-muted-foreground hover:bg-muted hover:text-foreground transition-colors"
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
