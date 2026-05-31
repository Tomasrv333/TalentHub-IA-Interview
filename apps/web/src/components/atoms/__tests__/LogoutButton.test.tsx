import { render, screen, fireEvent, waitFor } from '@testing-library/react'
import { vi, describe, it, expect, beforeEach } from 'vitest'
import LogoutButton from '../LogoutButton'

const mockLogout = vi.hoisted(() => vi.fn())

vi.mock('@/app/(dashboard)/actions', () => ({
  logout: mockLogout,
}))

describe('LogoutButton', () => {
  beforeEach(() => {
    vi.clearAllMocks()
  })

  it('renders the logout button', () => {
    render(<LogoutButton />)
    expect(screen.getByRole('button', { name: /cerrar sesión/i })).toBeInTheDocument()
  })

  it('calls logout action on click (AC01.4)', async () => {
    mockLogout.mockResolvedValueOnce(undefined)
    render(<LogoutButton />)

    fireEvent.click(screen.getByRole('button', { name: /cerrar sesión/i }))

    await waitFor(() => {
      expect(mockLogout).toHaveBeenCalledTimes(1)
    })
  })

  it('disables button while logout is in progress', async () => {
    mockLogout.mockReturnValueOnce(new Promise(() => {}))
    render(<LogoutButton />)

    fireEvent.click(screen.getByRole('button', { name: /cerrar sesión/i }))

    await waitFor(() => {
      expect(screen.getByRole('button')).toBeDisabled()
      expect(screen.getByRole('button')).toHaveTextContent(/cerrando/i)
    })
  })
})
