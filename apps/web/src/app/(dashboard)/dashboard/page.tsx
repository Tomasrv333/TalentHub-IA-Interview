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
          <h1 className="text-2xl font-bold text-foreground">Mis vacantes</h1>
          <p className="mt-1 text-sm text-muted-foreground">
            Bienvenido, <span className="font-medium text-foreground/80">{user?.email}</span>
          </p>
        </div>
        <Link
          href="/jobs/new"
          aria-label="Crear nueva vacante"
          className="rounded-lg bg-gradient-to-r from-[oklch(0.491_0.293_293.1)] to-[oklch(0.482_0.254_264.4)] px-4 py-2.5 text-sm font-semibold text-white transition-opacity hover:opacity-90 focus:outline-none focus:ring-2 focus:ring-ring/50 focus:ring-offset-2 glow-primary dark:from-[oklch(0.723_0.173_293.7)] dark:to-[oklch(0.636_0.161_264.4)]"
        >
          + Nueva vacante
        </Link>
      </div>
      <JobsTable jobs={jobs} />
    </div>
  )
}
