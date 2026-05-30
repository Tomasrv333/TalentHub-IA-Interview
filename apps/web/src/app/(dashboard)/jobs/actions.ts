'use server'

import { redirect } from 'next/navigation'
import { createClient } from '@/lib/supabase/server'

interface CreateJobData {
  title: string
  description: string
  tech_stack: string
  language?: string
}

export async function createJob(data: CreateJobData): Promise<void> {
  const supabase = await createClient()

  // getUser() valida el token contra Supabase (no solo lee cookies)
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) throw new Error('No hay sesión activa.')

  // getSession() para obtener el access_token que enviamos al backend Python
  const { data: { session } } = await supabase.auth.getSession()
  const token = session?.access_token
  if (!token) throw new Error('Token no disponible.')

  const apiUrl = process.env.API_URL ?? 'http://localhost:8000'
  const res = await fetch(`${apiUrl}/api/v1/jobs`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${token}`,
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(data),
  })

  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    const message = body?.errors?.[0] ?? 'Error al crear la vacante.'
    throw new Error(message)
  }

  redirect('/dashboard')
}
