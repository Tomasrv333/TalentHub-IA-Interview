import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import ProfileForm from '../ProfileForm'

const mockUpdateProfile = vi.fn()

vi.mock('@/app/(dashboard)/profile/actions', () => ({
  updateProfile: (...args: unknown[]) => mockUpdateProfile(...args),
}))

describe('ProfileForm', () => {
  beforeEach(() => {
    mockUpdateProfile.mockReset()
  })

  it('renderiza campo de nombre de empresa y input de logo', () => {
    render(<ProfileForm initialCompanyName="" initialLogoUrl={null} />)

    expect(screen.getByLabelText(/nombre de empresa/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/logo/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /guardar/i })).toBeInTheDocument()
  })

  it('muestra el nombre de empresa inicial', () => {
    render(<ProfileForm initialCompanyName="Acme Corp" initialLogoUrl={null} />)

    expect(screen.getByDisplayValue('Acme Corp')).toBeInTheDocument()
  })

  it('muestra el logo actual si existe', () => {
    render(
      <ProfileForm
        initialCompanyName="Acme"
        initialLogoUrl="https://example.com/logo.png"
      />,
    )

    const img = screen.getByRole('img', { name: /logo actual/i })
    expect(img).toHaveAttribute('src', 'https://example.com/logo.png')
  })

  it('llama a updateProfile al hacer submit con datos válidos', async () => {
    mockUpdateProfile.mockResolvedValueOnce({ success: true })
    const user = userEvent.setup()

    render(<ProfileForm initialCompanyName="" initialLogoUrl={null} />)

    await user.clear(screen.getByLabelText(/nombre de empresa/i))
    await user.type(screen.getByLabelText(/nombre de empresa/i), 'Nueva Empresa')
    await user.click(screen.getByRole('button', { name: /guardar/i }))

    await waitFor(() => expect(mockUpdateProfile).toHaveBeenCalledOnce())
  })

  it('muestra mensaje de éxito tras guardar', async () => {
    mockUpdateProfile.mockResolvedValueOnce({ success: true })
    const user = userEvent.setup()

    render(<ProfileForm initialCompanyName="Corp" initialLogoUrl={null} />)
    await user.click(screen.getByRole('button', { name: /guardar/i }))

    await waitFor(() =>
      expect(screen.getByRole('status')).toHaveTextContent(/guardado/i),
    )
  })

  it('muestra mensaje de error si la acción falla', async () => {
    mockUpdateProfile.mockRejectedValueOnce(new Error('network error'))
    const user = userEvent.setup()

    render(<ProfileForm initialCompanyName="Corp" initialLogoUrl={null} />)
    await user.click(screen.getByRole('button', { name: /guardar/i }))

    await waitFor(() =>
      expect(screen.getByRole('alert')).toHaveTextContent(/error/i),
    )
  })

  it('deshabilita el botón durante el guardado', async () => {
    mockUpdateProfile.mockImplementation(() => new Promise(() => {}))
    const user = userEvent.setup()

    render(<ProfileForm initialCompanyName="Corp" initialLogoUrl={null} />)
    await user.click(screen.getByRole('button', { name: /guardar/i }))

    expect(screen.getByRole('button', { name: /guardando/i })).toBeDisabled()
  })
})
