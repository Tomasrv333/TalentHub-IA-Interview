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
    <main className="bg-gradient-brand flex min-h-screen items-center justify-center px-4">
      <div className="w-full max-w-sm animate-fade-in-up">
        <div className="glass border-diffused rounded-2xl p-8 shadow-xl shadow-black/10">
          <div className="mb-8 text-center">
            <h1 className="gradient-text text-2xl font-bold">Aura Interviewer</h1>
            <p className="mt-1 text-sm text-muted-foreground">
              Inicia sesión para gestionar tus vacantes
            </p>
          </div>
          <LoginForm />
        </div>
      </div>
    </main>
  )
}
