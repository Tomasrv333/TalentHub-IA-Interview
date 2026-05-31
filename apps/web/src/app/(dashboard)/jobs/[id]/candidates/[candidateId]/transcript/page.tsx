import Link from 'next/link'
import { createClient } from '@/lib/supabase/server'
import { notFound } from 'next/navigation'

interface TranscriptPageProps {
  params: Promise<{ id: string; candidateId: string }>
  searchParams: Promise<{ session?: string }>
}

interface Message {
  id: string
  role: string
  content: string
  turn_number: number
  created_at: string
}

async function fetchTranscript(sessionId: string, token: string): Promise<Message[]> {
  const apiUrl = process.env.API_URL ?? 'http://localhost:8000'
  const res = await fetch(`${apiUrl}/api/v1/interview/sessions/${sessionId}/transcript`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: 'no-store',
  })
  if (!res.ok) return []
  const body = await res.json()
  return body?.data ?? []
}

export default async function TranscriptPage({ params, searchParams }: TranscriptPageProps) {
  const { id: jobId, candidateId } = await params
  const { session: sessionId } = await searchParams
  if (!sessionId) notFound()

  const supabase = await createClient()
  const { data: { session } } = await supabase.auth.getSession()
  const token = session?.access_token ?? ''

  const messages = await fetchTranscript(sessionId, token)

  return (
    <div className="flex flex-col gap-6 max-w-2xl">
      <div>
        <Link href={`/jobs/${jobId}/candidates/${candidateId}/report?session=${sessionId}`}
          className="text-sm text-gray-500 hover:text-gray-700">
          ← Reporte
        </Link>
        <h1 className="mt-1 text-2xl font-bold text-gray-900">Transcripción de la entrevista</h1>
        <p className="mt-1 text-sm text-gray-500">{messages.length} mensajes</p>
      </div>

      {/* AC27.1 — chat estilo burbuja con diferenciación visual */}
      <div className="flex flex-col gap-3">
        {messages.map((msg) => (
          <div key={msg.id} className={`flex ${msg.role === 'assistant' ? 'justify-start' : 'justify-end'}`}>
            <div className={`max-w-[80%] rounded-2xl px-4 py-3
              ${msg.role === 'assistant'
                ? 'rounded-tl-sm bg-gray-100 text-gray-800'
                : 'rounded-tr-sm bg-blue-600 text-white'
              }`}>
              <p className="text-xs font-semibold mb-1 opacity-60">
                {msg.role === 'assistant' ? 'Entrevistador IA' : 'Candidato'}
              </p>
              <p className="text-sm leading-relaxed">{msg.content}</p>
              {/* AC27.2 — marca de tiempo */}
              <p className="mt-1 text-right text-xs opacity-50">
                {new Date(msg.created_at).toLocaleTimeString('es-CO', { hour: '2-digit', minute: '2-digit' })}
              </p>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}
