import { notFound } from 'next/navigation'
import { createClient } from '@/lib/supabase/server'
import JobEditForm from '@/components/organisms/JobEditForm'

interface Props {
  params: Promise<{ id: string }>
}

export default async function EditJobPage({ params }: Props) {
  const { id } = await params
  const supabase = await createClient()
  const { data: { session } } = await supabase.auth.getSession()

  if (!session?.access_token) notFound()

  const apiUrl = process.env.API_URL ?? 'http://localhost:8000'
  const res = await fetch(`${apiUrl}/api/v1/jobs/${id}`, {
    headers: { Authorization: `Bearer ${session.access_token}` },
    cache: 'no-store',
  }).catch(() => null)

  if (!res?.ok) notFound()

  const body = await res.json()
  const job = body?.data

  if (job?.status === 'closed') notFound()

  return (
    <div className="max-w-2xl">
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Editar vacante</h1>
      <JobEditForm job={job} />
    </div>
  )
}
