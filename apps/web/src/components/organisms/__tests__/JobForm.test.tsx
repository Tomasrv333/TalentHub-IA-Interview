import { render, screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { describe, it, expect, vi, beforeEach } from 'vitest'
import { createJob } from '@/app/(dashboard)/jobs/actions'
import JobForm from '../JobForm'

// Patrón correcto: vi.fn() directamente en el factory
vi.mock('@/app/(dashboard)/jobs/actions', () => ({
  createJob: vi.fn(),
}))

const mockedCreateJob = vi.mocked(createJob)

describe('JobForm — comportamiento del componente', () => {
  beforeEach(() => {
    mockedCreateJob.mockReset()
  })

  it('renderiza campos title, description y tech_stack', () => {
    render(<JobForm />)

    expect(screen.getByLabelText(/título/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/descripción/i)).toBeInTheDocument()
    expect(screen.getByLabelText(/stack tecnológico/i)).toBeInTheDocument()
    expect(screen.getByRole('button', { name: /crear vacante/i })).toBeInTheDocument()
  })

  it('llama a createJob con title, description y tech_stack correctos', async () => {
    mockedCreateJob.mockResolvedValueOnce(undefined)
    const user = userEvent.setup()

    render(<JobForm />)
    await user.type(screen.getByLabelText(/título/i), 'Backend Engineer')
    await user.type(screen.getByLabelText(/descripción/i), 'Build scalable APIs')
    await user.type(screen.getByLabelText(/stack tecnológico/i), 'Python, FastAPI')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    await waitFor(() => expect(mockedCreateJob).toHaveBeenCalledOnce())
    expect(mockedCreateJob).toHaveBeenCalledWith({
      title: 'Backend Engineer',
      description: 'Build scalable APIs',
      tech_stack: 'Python, FastAPI',
    })
  })

  it('muestra error y NO llama a createJob si el título está vacío (AC03.1)', async () => {
    const user = userEvent.setup()
    render(<JobForm />)

    await user.type(screen.getByLabelText(/descripción/i), 'Some description')
    await user.type(screen.getByLabelText(/stack tecnológico/i), 'Python')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    expect(screen.getByRole('alert')).toHaveTextContent(/título.*obligatorio/i)
    expect(mockedCreateJob).not.toHaveBeenCalled()
  })

  it('muestra error y NO llama a createJob si la descripción está vacía (AC03.1)', async () => {
    const user = userEvent.setup()
    render(<JobForm />)

    await user.type(screen.getByLabelText(/título/i), 'Dev')
    await user.type(screen.getByLabelText(/stack tecnológico/i), 'Python')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    expect(screen.getByRole('alert')).toHaveTextContent(/descripción.*obligatoria/i)
    expect(mockedCreateJob).not.toHaveBeenCalled()
  })

  it('muestra error y NO llama a createJob si el stack está vacío (AC03.1)', async () => {
    const user = userEvent.setup()
    render(<JobForm />)

    await user.type(screen.getByLabelText(/título/i), 'Dev')
    await user.type(screen.getByLabelText(/descripción/i), 'Build things')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    expect(screen.getByRole('alert')).toHaveTextContent(/stack.*obligatorio/i)
    expect(mockedCreateJob).not.toHaveBeenCalled()
  })

  it('muestra el error que devuelve el servidor', async () => {
    mockedCreateJob.mockRejectedValueOnce(new Error('Token no disponible.'))
    const user = userEvent.setup()

    render(<JobForm />)
    await user.type(screen.getByLabelText(/título/i), 'Dev')
    await user.type(screen.getByLabelText(/descripción/i), 'desc')
    await user.type(screen.getByLabelText(/stack tecnológico/i), 'Python')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    await waitFor(() =>
      expect(screen.getByRole('alert')).toHaveTextContent(/token no disponible/i),
    )
  })

  it('deshabilita el botón mientras se envía el formulario', async () => {
    mockedCreateJob.mockImplementation(() => new Promise(() => {}))
    const user = userEvent.setup()

    render(<JobForm />)
    await user.type(screen.getByLabelText(/título/i), 'Dev')
    await user.type(screen.getByLabelText(/descripción/i), 'Build things')
    await user.type(screen.getByLabelText(/stack tecnológico/i), 'Python')
    await user.click(screen.getByRole('button', { name: /crear vacante/i }))

    expect(screen.getByRole('button', { name: /creando/i })).toBeDisabled()
  })
})
