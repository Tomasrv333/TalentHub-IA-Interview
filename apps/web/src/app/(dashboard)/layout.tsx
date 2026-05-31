import Link from 'next/link'
import { redirect } from 'next/navigation'
import { createClient } from '@/lib/supabase/server'
import LogoutButton from '@/components/atoms/LogoutButton'

export default async function DashboardLayout({ children }: { children: React.ReactNode }) {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()

  if (!user) {
    redirect('/login')
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <header className="border-b border-gray-200 bg-white px-6 py-4">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-6">
            <span className="text-lg font-semibold text-gray-900">Aura Interviewer</span>
            <nav className="flex items-center gap-4">
              <Link href="/dashboard" className="text-sm text-gray-600 hover:text-gray-900 transition-colors" aria-label="Ir al dashboard">
                Dashboard
              </Link>
              <Link href="/jobs/new" className="text-sm text-gray-600 hover:text-gray-900 transition-colors" aria-label="Crear nueva vacante">
                Vacantes
              </Link>
              <Link href="/profile" className="text-sm text-gray-600 hover:text-gray-900 transition-colors" aria-label="Ir al perfil">
                Perfil
              </Link>
              <Link href="/admin" className="text-sm text-gray-600 hover:text-gray-900 transition-colors" aria-label="Configuración admin">
                Admin
              </Link>
            </nav>
          </div>
          <div className="flex items-center gap-4">
            <span className="text-sm text-gray-500">{user.email}</span>
            <LogoutButton />
          </div>
        </div>
      </header>
      <main className="p-6">{children}</main>
    </div>
  )
}
