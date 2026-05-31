import { notFound } from 'next/navigation'
import PublicJobView from '@/components/organisms/PublicJobView'

interface PublicJobPageProps {
  params: Promise<{ jobId: string }>
}

export interface PublicJobData {
  id: string
  title: string
  description: string
  tech_stack: string
  language: string
  company_name: string
  logo_url: string | null
}

async function fetchPublicJob(jobId: string): Promise<PublicJobData | null> {
  const apiUrl = process.env.API_URL ?? 'http://localhost:8000'
  try {
    const res = await fetch(`${apiUrl}/api/v1/jobs/${jobId}/public`, {
      cache: 'no-store',
    })
    if (res.status === 404 || res.status === 403) return null
    if (!res.ok) return null
    const body = await res.json()
    return body?.data ?? null
  } catch {
    return null
  }
}

export async function generateMetadata({ params }: PublicJobPageProps) {
  const { jobId } = await params
  const job = await fetchPublicJob(jobId)
  if (!job) return { title: 'Vacante no disponible' }
  return { title: `${job.title} — ${job.company_name || 'Aura Interviewer'}` }
}

export default async function PublicJobPage({ params }: PublicJobPageProps) {
  const { jobId } = await params
  const job = await fetchPublicJob(jobId)

  if (!job) notFound()

  return <PublicJobView job={job} />
}
