import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { updateProfile } from '@/app/(dashboard)/profile/actions'
import ProfileForm from '../ProfileForm'

// Patrón correcto: vi.fn() directamente en el factory, sin closure externa
vi.mock('@/app/(dashboard)/profile/actions', () => ({
  updateProfile: vi.fn(),
}))

const mockedUpdateProfile = vi.mocked(updateProfile)

describe('ProfileForm — comportamiento del componente', () => {
  beforeEach(() => {
    mockedUpdateProfile.mockReset()
  })

  it('renderiza campo de nombre de empresa e input de logo', () => {
    render(<ProfileForm initialCompanyName="" initialLogoUrl={null} />)

    expect(screen.getByLabelText(/nombre de empresa/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/^logo/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /guardar perfil/i })).toBeInTheDocument()
  })

  it('muestra el nombre de empresa recibido como prop', () => {
    render(<ProfileForm initialCompanyName="Acme Corp" initialLogoUrl={null} />)

    expect(screen.getByDisplayValue('Acme Corp')).toBeInTheDocument()
  })

  it('muestra el logo actual si se pasa initialLogoUrl', () => {
    render(
      <ProfileForm initialCompanyName="Acme" initialLogoUrl="https://example.com/logo.png" />,
    )

    const img = screen.getByRole('img', { name: /logo actual/i })
    expect(img).toHaveAttribute('src', 'https://example.com/logo.png')
  })

  it('llama a updateProfile con un FormData que incluye company_name', async () => {
    mockedUpdateProfile.mockResolvedValueOnce(undefined)
    const user = userEvent.setup()

    render(<ProfileForm initialCompanyName="" initialLogoUrl={null} />)
    await user.type(screen.getByLabelText(/nombre de empresa/i), 'Nueva Empresa')
    await user.click(screen.getByRole('button', { name: /guardar perfil/i }))

    await waitFor(() => expect(mockedUpdateProfile).toHaveBeenCalledOnce())

    const [formDataArg] = mockedUpdateProfile.mock.calls[0]
    expect(formDataArg).toBeInstanceOf(FormData)
    expect((formDataArg as FormData).get('company_name')).toBe('Nueva Empresa')
  })

  it('muestra mensaje de éxito tras guardar correctamente', async () => {
    mockedUpdateProfile.mockResolvedValueOnce(undefined)
    const user = userEvent.setup()

    render(<ProfileForm initialCompanyName="Corp" initialLogoUrl={null} />)
    await user.click(screen.getByRole('button', { name: /guardar perfil/i }))

    await waitFor(() =>
      expect(screen.getByRole('status')).toHaveTextContent(/guardado correctamente/i),
    )
  })

  it('muestra el mensaje de error que devuelve la action', async () => {
    mockedUpdateProfile.mockRejectedValueOnce(new Error('Token no disponible.'))
    const user = userEvent.setup()

    render(<ProfileForm initialCompanyName="Corp" initialLogoUrl={null} />)
    await user.click(screen.getByRole('button', { name: /guardar perfil/i }))

    await waitFor(() =>
      expect(screen.getByRole('alert')).toHaveTextContent(/token no disponible/i),
    )
  })

  it('deshabilita el botón mientras está guardando', async () => {
    mockedUpdateProfile.mockImplementation(() => new Promise(() => {}))
    const user = userEvent.setup()

    render(<ProfileForm initialCompanyName="Corp" initialLogoUrl={null} />)
    await user.click(screen.getByRole('button', { name: /guardar perfil/i }))

    expect(screen.getByRole('button', { name: /guardando/i })).toBeDisabled()
  })
})
