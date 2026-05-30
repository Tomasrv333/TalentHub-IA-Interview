import Link from 'next/link'
import { createClient } from '@/lib/supabase/server'
import { getJobs } from '@/app/(dashboard)/jobs/actions'
import JobsTable from '@/components/organisms/JobsTable'

export const metadata = { title: 'Dashboard — Aura Interviewer' }

export default async function DashboardPage() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  const jobs = await getJobs()

  return (
    <div className="flex flex-col gap-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Mis vacantes</h1>
          <p className="mt-1 text-sm text-gray-500">
            Bienvenido, <span className="font-medium text-gray-700">{user?.email}</span>
          </p>
        </div>
        <Link
          href="/jobs/new"
          aria-label="Crear nueva vacante"
          className="rounded-md bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
        >
          + Nueva vacante
        </Link>
      </div>
      <JobsTable jobs={jobs} />
    </div>
  )
}
