import AdminSettings from '@/components/organisms/AdminSettings'
import { createClient } from '@/lib/supabase/server'

export const metadata = { title: 'Configuración Admin — Aura Interviewer' }

interface Setting {
  key: string
  value: string
  description: string | null
}

async function fetchSettings(token: string): Promise<Setting[]> {
  const apiUrl = process.env.API_URL ?? 'http://localhost:8000'
  try {
    const res = await fetch(`${apiUrl}/api/v1/admin/settings`, {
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

export default async function AdminPage() {
  const supabase = await createClient()
  const { data: { session } } = await supabase.auth.getSession()
  const token = session?.access_token ?? ''
  const settings = await fetchSettings(token)

  return (
    <div className="flex flex-col gap-6 max-w-xl">
      <div>
        <h1 className="text-2xl font-bold text-gray-900">Configuración del sistema</h1>
        <p className="mt-1 text-sm text-gray-500">
          Los cambios se aplican sin reiniciar el backend.
        </p>
      </div>
      <AdminSettings initialSettings={settings} />
    </div>
  )
}
