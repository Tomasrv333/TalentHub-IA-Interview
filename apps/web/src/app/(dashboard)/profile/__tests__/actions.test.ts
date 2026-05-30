import { describe, it, expect, vi, beforeEach } from 'vitest'

// ── Mocks de infraestructura (deben ir antes del import del módulo bajo prueba) ──

// next/headers — necesario porque createClient usa cookies()
vi.mock('next/headers', () => ({
  cookies: vi.fn().mockResolvedValue({
    getAll: () => [],
    set: vi.fn(),
  }),
}))

// @supabase/ssr — el createServerClient que usa server.ts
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

// ── Import del módulo bajo prueba (después de los mocks) ──
import { updateProfile } from '../actions'
import { createServerClient } from '@supabase/ssr'

const mockedCreateServerClient = vi.mocked(createServerClient)

describe('updateProfile — server action', () => {
  beforeEach(() => {
    vi.stubEnv('API_URL', 'http://localhost:8000')
    vi.stubGlobal('fetch', vi.fn())
    mockedCreateServerClient.mockClear()
  })

  it('llama a PUT /api/v1/profile con Authorization: Bearer <token>', async () => {
    vi.mocked(fetch).mockResolvedValueOnce({ ok: true } as Response)

    const formData = new FormData()
    formData.append('company_name', 'Acme Corp')
    await updateProfile(formData)

    expect(fetch).toHaveBeenCalledWith(
      'http://localhost:8000/api/v1/profile',
      expect.objectContaining({
        method: 'PUT',
        headers: expect.objectContaining({ Authorization: 'Bearer fake-jwt-token' }),
        body: formData,
      }),
    )
  })

  it('lanza "No hay sesión activa." cuando getUser devuelve null', async () => {
    mockedCreateServerClient.mockReturnValueOnce({
      auth: {
        getUser: vi.fn().mockResolvedValue({ data: { user: null }, error: null }),
        getSession: vi.fn().mockResolvedValue({ data: { session: null }, error: null }),
      },
    } as ReturnType<typeof createServerClient>)

    await expect(updateProfile(new FormData())).rejects.toThrow('No hay sesión activa.')
    expect(fetch).not.toHaveBeenCalled()
  })

  it('lanza el mensaje de error que devuelve el backend (res.ok = false)', async () => {
    vi.mocked(fetch).mockResolvedValueOnce({
      ok: false,
      json: () => Promise.resolve({ errors: ['company_name no puede estar vacío'] }),
    } as Response)

    await expect(updateProfile(new FormData())).rejects.toThrow(
      'company_name no puede estar vacío',
    )
  })

  it('lanza mensaje genérico si el backend devuelve JSON sin errors', async () => {
    vi.mocked(fetch).mockResolvedValueOnce({
      ok: false,
      json: () => Promise.resolve({}),
    } as Response)

    await expect(updateProfile(new FormData())).rejects.toThrow('Error al guardar el perfil.')
  })
})
