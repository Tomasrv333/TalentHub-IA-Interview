import { createClient } from '@/lib/supabase/server'
import ProfileForm from '@/components/organisms/ProfileForm'

export default async function ProfilePage() {
  const supabase = await createClient()
  const {
    data: { session },
  } = await supabase.auth.getSession()

  let companyName = ''
  let logoUrl: string | null = null

  if (session?.access_token) {
    const apiUrl = process.env.API_URL ?? 'http://localhost:8000'
    const res = await fetch(`${apiUrl}/api/v1/profile`, {
      headers: { Authorization: `Bearer ${session.access_token}` },
      cache: 'no-store',
    }).catch(() => null)

    if (res?.ok) {
      const body = await res.json()
      companyName = body?.data?.company_name ?? ''
      logoUrl = body?.data?.logo_url ?? null
    }
  }

  return (
    <div className="max-w-2xl">
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Perfil de empresa</h1>
      <ProfileForm initialCompanyName={companyName} initialLogoUrl={logoUrl} />
    </div>
  )
}
