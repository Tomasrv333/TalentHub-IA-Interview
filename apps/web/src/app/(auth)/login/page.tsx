import { redirect } from 'next/navigation'
import { createClient } from '@/lib/supabase/server'
import LoginForm from '@/components/organisms/LoginForm'

export const metadata = {
  title: 'Iniciar sesión — Aura Interviewer',
}

export default async function LoginPage() {
  const supabase = await createClient()
  const { data } = await supabase.auth.getUser()

  if (data.user) {
    redirect('/dashboard')
  }

  return (
    <main className="flex min-h-screen items-center justify-center bg-gray-50 px-4">
      <div className="w-full max-w-sm rounded-xl border border-gray-200 bg-white p-8 shadow-sm">
        <div className="mb-8 text-center">
          <h1 className="text-2xl font-bold text-gray-900">Aura Interviewer</h1>
          <p className="mt-1 text-sm text-gray-500">Inicia sesión para gestionar tus vacantes</p>
        </div>
        <LoginForm />
      </div>
    </main>
  )
}
