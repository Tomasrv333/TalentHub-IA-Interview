import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import JobForm from '../JobForm'

const mockCreateJob = vi.fn()

vi.mock('@/app/(dashboard)/jobs/actions', () => ({
  createJob: (...args: unknown[]) => mockCreateJob(...args),
}))

describe('JobForm', () => {
  beforeEach(() => {
    mockCreateJob.mockReset()
  })

  it('renderiza campos title, description y tech_stack', () => {
    render(<JobForm />)

    expect(screen.getByLabelText(/título/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/descripción/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/stack tecnológico/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /crear vacante/i })).toBeInTheDocument()
  })

  it('llama a createJob con los datos correctos al hacer submit', async () => {
    mockCreateJob.mockResolvedValueOnce(undefined)
    const user = userEvent.setup()

    render(<JobForm />)

    await user.type(screen.getByLabelText(/título/i), 'Backend Engineer')
    await user.type(screen.getByLabelText(/descripción/i), 'Build scalable APIs')
    await user.type(screen.getByLabelText(/stack tecnológico/i), 'Python, FastAPI')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    await waitFor(() => expect(mockCreateJob).toHaveBeenCalledOnce())
    const [arg] = mockCreateJob.mock.calls[0]
    expect(arg.title).toBe('Backend Engineer')
    expect(arg.description).toBe('Build scalable APIs')
    expect(arg.tech_stack).toBe('Python, FastAPI')
  })

  it('muestra error de validación si título está vacío (AC03.1)', async () => {
    const user = userEvent.setup()
    render(<JobForm />)

    await user.type(screen.getByLabelText(/descripción/i), 'Some description')
    await user.type(screen.getByLabelText(/stack tecnológico/i), 'Python')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    await waitFor(() =>
      expect(screen.getByRole('alert')).toHaveTextContent(/título/i),
    )
    expect(mockCreateJob).not.toHaveBeenCalled()
  })

  it('muestra error de validación si descripción está vacía (AC03.1)', async () => {
    const user = userEvent.setup()
    render(<JobForm />)

    await user.type(screen.getByLabelText(/título/i), 'Dev')
    await user.type(screen.getByLabelText(/stack tecnológico/i), 'Python')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    await waitFor(() =>
      expect(screen.getByRole('alert')).toHaveTextContent(/descripción/i),
    )
    expect(mockCreateJob).not.toHaveBeenCalled()
  })

  it('muestra error de validación si stack tecnológico está vacío (AC03.1)', async () => {
    const user = userEvent.setup()
    render(<JobForm />)

    await user.type(screen.getByLabelText(/título/i), 'Dev')
    await user.type(screen.getByLabelText(/descripción/i), 'Build things')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    await waitFor(() =>
      expect(screen.getByRole('alert')).toHaveTextContent(/stack/i),
    )
    expect(mockCreateJob).not.toHaveBeenCalled()
  })

  it('deshabilita el botón mientras se envía el formulario', async () => {
    mockCreateJob.mockImplementation(() => new Promise(() => {}))
    const user = userEvent.setup()

    render(<JobForm />)
    await user.type(screen.getByLabelText(/título/i), 'Dev')
    await user.type(screen.getByLabelText(/descripción/i), 'Build things')
    await user.type(screen.getByLabelText(/stack tecnológico/i), 'Python')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    expect(screen.getByRole('button', { name: /creando/i })).toBeDisabled()
  })
})
