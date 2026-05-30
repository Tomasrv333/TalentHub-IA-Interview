'use server'

import { createClient } from '@/lib/supabase/server'

export async function updateProfile(formData: FormData): Promise<void> {
  const supabase = await createClient()

  // getUser() valida el token contra Supabase (no solo lee cookies)
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) throw new Error('No hay sesión activa.')

  // getSession() para obtener el access_token que enviamos al backend Python
  const { data: { session } } = await supabase.auth.getSession()
  const token = session?.access_token
  if (!token) throw new Error('Token no disponible.')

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
