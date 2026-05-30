import { createClient } from '@/lib/supabase/server'

export const metadata = {
  title: 'Dashboard — Aura Interviewer',
}

export default async function DashboardPage() {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()

  return (
    <div>
      <h1 className="text-2xl font-bold text-gray-900">Dashboard</h1>
      <p className="mt-2 text-sm text-gray-500">
        Bienvenido, <span className="font-medium text-gray-700">{user?.email}</span>
      </p>
    </div>
  )
}
