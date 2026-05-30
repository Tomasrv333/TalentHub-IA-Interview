'use client'

import { FormEvent, useState } from 'react'
import { useRouter } from 'next/navigation'
import { createClient } from '@/lib/supabase/client'
import AuthFormField from '@/components/molecules/AuthFormField'
import type { LoginFormState } from '@/types/auth'

export default function LoginForm() {
  const router = useRouter()
  const [state, setState] = useState<LoginFormState>({
    email: '',
    password: '',
    isLoading: false,
    error: null,
  })

  const handleSubmit = async (e: FormEvent<HTMLFormElement>) => {
    e.preventDefault()
    setState((prev) => ({ ...prev, isLoading: true, error: null }))

    const supabase = createClient()
    const { error } = await supabase.auth.signInWithPassword({
      email: state.email,
      password: state.password,
    })

    if (error) {
      setState((prev) => ({
        ...prev,
        isLoading: false,
        error: 'Credenciales inválidas. Verifica tu correo y contraseña.',
      }))
      return
    }

    router.push('/dashboard')
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-5" noValidate>
      {state.error && (
        <div
          role="alert"
          className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700"
        >
          {state.error}
        </div>
      )}

      <AuthFormField
        id="email"
        label="Correo electrónico"
        type="email"
        placeholder="reclutador@empresa.com"
        value={state.email}
        onChange={(e) => setState((prev) => ({ ...prev, email: e.target.value }))}
        disabled={state.isLoading}
        required
        autoComplete="email"
        aria-label="Correo electrónico"
      />

      <AuthFormField
        id="password"
        label="Contraseña"
        type="password"
        placeholder="••••••••"
        value={state.password}
        onChange={(e) => setState((prev) => ({ ...prev, password: e.target.value }))}
        disabled={state.isLoading}
        required
        autoComplete="current-password"
        aria-label="Contraseña"
      />

      <button
        type="submit"
        disabled={state.isLoading}
        aria-label="Iniciar sesión"
        className="mt-1 w-full rounded-md bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 active:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {state.isLoading ? 'Iniciando sesión...' : 'Iniciar sesión'}
      </button>
    </form>
  )
}
