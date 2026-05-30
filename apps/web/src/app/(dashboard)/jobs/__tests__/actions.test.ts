import { describe, it, expect, vi, beforeEach } from 'vitest'

// ── Mocks de infraestructura ──

vi.mock('next/headers', () => ({
  cookies: vi.fn().mockResolvedValue({
    getAll: () => [],
    set: vi.fn(),
  }),
}))

vi.mock('next/navigation', () => ({
  redirect: vi.fn(),
}))

vi.mock('@supabase/ssr', () => ({
  createServerClient: vi.fn(() => ({
    auth: {
      getUser: vi.fn().mockResolvedValue({ data: { user: { id: 'user-123' } }, error: null }),
      getSession: vi.fn().mockResolvedValue({
        data: { session: { access_token: 'fake-jwt-token' } },
        error: null,
      }),
    },
  })),
}))

// ── Import del módulo bajo prueba ──
import { createJob } from '../actions'
import { createServerClient } from '@supabase/ssr'
import { redirect } from 'next/navigation'

const mockedCreateServerClient = vi.mocked(createServerClient)
const mockedRedirect = vi.mocked(redirect)

describe('createJob — server action', () => {
  beforeEach(() => {
    vi.stubEnv('API_URL', 'http://localhost:8000')
    vi.stubGlobal('fetch', vi.fn())
    mockedCreateServerClient.mockClear()
    mockedRedirect.mockClear()
  })

  it('llama a POST /api/v1/jobs con Authorization y Content-Type: application/json', async () => {
    vi.mocked(fetch).mockResolvedValueOnce({ ok: true } as Response)

    await createJob({ title: 'Dev', description: 'desc', tech_stack: 'Python' })

    expect(fetch).toHaveBeenCalledWith(
      'http://localhost:8000/api/v1/jobs',
      expect.objectContaining({
        method: 'POST',
        headers: expect.objectContaining({
          Authorization: 'Bearer fake-jwt-token',
          'Content-Type': 'application/json',
        }),
      }),
    )
  })

  it('envía title, description y tech_stack en el body JSON', async () => {
    vi.mocked(fetch).mockResolvedValueOnce({ ok: true } as Response)

    await createJob({ title: 'ML Engineer', description: 'Train models', tech_stack: 'Python, PyTorch' })

    const [, opts] = vi.mocked(fetch).mock.calls[0]
    const body = JSON.parse((opts as RequestInit).body as string)
    expect(body).toEqual(
      expect.objectContaining({
        title: 'ML Engineer',
        description: 'Train models',
        tech_stack: 'Python, PyTorch',
      }),
    )
  })

  it('redirige a /dashboard tras creación exitosa', async () => {
    vi.mocked(fetch).mockResolvedValueOnce({ ok: true } as Response)

    await createJob({ title: 'Dev', description: 'desc', tech_stack: 'Python' })

    expect(mockedRedirect).toHaveBeenCalledWith('/dashboard')
  })

  it('lanza "No hay sesión activa." cuando getUser devuelve null', async () => {
    mockedCreateServerClient.mockReturnValueOnce({
      auth: {
        getUser: vi.fn().mockResolvedValue({ data: { user: null }, error: null }),
        getSession: vi.fn().mockResolvedValue({ data: { session: null }, error: null }),
      },
    } as ReturnType<typeof createServerClient>)

    await expect(
      createJob({ title: 'Dev', description: 'desc', tech_stack: 'Python' }),
    ).rejects.toThrow('No hay sesión activa.')
    expect(fetch).not.toHaveBeenCalled()
  })

  it('lanza el mensaje de error del backend si res.ok === false', async () => {
    vi.mocked(fetch).mockResolvedValueOnce({
      ok: false,
      json: () => Promise.resolve({ errors: ['El título es obligatorio.'] }),
    } as Response)

    await expect(
      createJob({ title: '', description: 'desc', tech_stack: 'Python' }),
    ).rejects.toThrow('El título es obligatorio.')
  })

  it('lanza mensaje genérico si el backend no devuelve errors', async () => {
    vi.mocked(fetch).mockResolvedValueOnce({
      ok: false,
      json: () => Promise.resolve({}),
    } as Response)

    await expect(
      createJob({ title: 'Dev', description: 'desc', tech_stack: 'Python' }),
    ).rejects.toThrow('Error al crear la vacante.')
  })
})
