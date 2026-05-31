'use server'

import { redirect } from 'next/navigation'
import { createClient } from '@/lib/supabase/server'

interface CreateJobData { title: string; description: string; tech_stack: string; language?: string }
interface UpdateJobData { title: string; description: string; tech_stack: string }

async function getToken(): Promise<string> {
  const supabase = await createClient()
  const { data: { user } } = await supabase.auth.getUser()
  if (!user) throw new Error('No hay sesión activa.')
  const { data: { session } } = await supabase.auth.getSession()
  if (!session?.access_token) throw new Error('Token no disponible.')
  return session.access_token
}

const apiUrl = () => process.env.API_URL ?? 'http://localhost:8000'

export async function getJobs(): Promise<JobItem[]> {
  const token = await getToken()
  const res = await fetch(`${apiUrl()}/api/v1/jobs`, {
    headers: { Authorization: `Bearer ${token}` },
    cache: 'no-store',
  })
  if (!res.ok) return []
  const body = await res.json()
  return body?.data ?? []
}

export async function createJob(data: CreateJobData): Promise<void> {
  const token = await getToken()
  const res = await fetch(`${apiUrl()}/api/v1/jobs`, {
    method: 'POST',
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body?.errors?.[0] ?? 'Error al crear la vacante.')
  }
  redirect('/dashboard')
}

export async function updateJob(jobId: string, data: UpdateJobData): Promise<void> {
  const token = await getToken()
  const res = await fetch(`${apiUrl()}/api/v1/jobs/${jobId}`, {
    method: 'PUT',
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    body: JSON.stringify(data),
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body?.errors?.[0] ?? 'Error al actualizar la vacante.')
  }
  redirect('/dashboard')
}

export async function changeJobStatus(jobId: string, newStatus: 'active' | 'closed'): Promise<void> {
  const token = await getToken()
  const res = await fetch(`${apiUrl()}/api/v1/jobs/${jobId}/status`, {
    method: 'PATCH',
    headers: { Authorization: `Bearer ${token}`, 'Content-Type': 'application/json' },
    body: JSON.stringify({ status: newStatus }),
  })
  if (!res.ok) {
    const body = await res.json().catch(() => ({}))
    throw new Error(body?.errors?.[0] ?? 'Error al cambiar el estado.')
  }
}

export interface JobItem {
  id: string
  title: string
  description: string
  tech_stack: string
  language: string
  status: string
  created_at: string
}
