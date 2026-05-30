'use server'

import { createClient } from '@/lib/supabase/server'

export async function updateProfile(formData: FormData): Promise<void> {
  const supabase = await createClient()
  const {
    data: { session },
  } = await supabase.auth.getSession()

  const token = session?.access_token
  if (!token) throw new Error('No hay sesión activa.')

  const apiUrl = process.env.API_URL ?? 'http://localhost:8000'
  const res = await fetch(`${apiUrl}/api/v1/profile`, {
    method: 'PUT',
    headers: { Authorization: `Bearer ${token}` },
    body: formData,
  })

  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    const message = body?.errors?.[0] ?? 'Error al guardar el perfil.'
    throw new Error(message)
  }
}
