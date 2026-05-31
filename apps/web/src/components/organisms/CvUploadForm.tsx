'use client'

import { useRef, useState } from 'react'
import { useRouter } from 'next/navigation'

const MAX_SIZE_BYTES = 5 * 1024 * 1024 // 5 MB
const ACCEPTED_MIME = 'application/pdf'

type UploadState = 'idle' | 'validating' | 'uploading' | 'error'

interface CvUploadFormProps {
  jobId: string
}

export default function CvUploadForm({ jobId }: CvUploadFormProps) {
  const router = useRouter()
  const inputRef = useRef<HTMLInputElement>(null)
  const [file, setFile] = useState<File | null>(null)
  const [state, setState] = useState<UploadState>('idle')
  const [error, setError] = useState<string | null>(null)

  function validate(f: File): string | null {
    if (f.type !== ACCEPTED_MIME) return 'Solo se aceptan archivos PDF.'
    if (f.size > MAX_SIZE_BYTES) return 'El archivo supera el límite de 5 MB.'
    return null
  }

  function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const selected = e.target.files?.[0]
    if (!selected) return

    setState('validating')
    setError(null)
    const validationError = validate(selected)
    if (validationError) {
      setError(validationError)
      setState('error')
      setFile(null)
      if (inputRef.current) inputRef.current.value = ''
      return
    }
    setFile(selected)
    setState('idle')
  }

  function handleDrop(e: React.DragEvent<HTMLDivElement>) {
    e.preventDefault()
    const dropped = e.dataTransfer.files[0]
    if (!dropped) return

    setState('validating')
    setError(null)
    const validationError = validate(dropped)
    if (validationError) {
      setError(validationError)
      setState('error')
      setFile(null)
      return
    }
    setFile(dropped)
    setState('idle')
  }

  async function handleSubmit(e: React.FormEvent) {
    e.preventDefault()
    if (!file) return

    setState('uploading')
    setError(null)

    try {
      const formData = new FormData()
      formData.append('file', file)
      formData.append('job_id', jobId)

      const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000'
      const res = await fetch(`${apiUrl}/api/v1/candidates/cv`, {
        method: 'POST',
        body: formData,
      })

      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        throw new Error(body?.errors?.[0] ?? 'Error al procesar el CV.')
      }

      const body = await res.json()
      const { cv_url, cv_text } = body.data

      const params = new URLSearchParams({
        cv_url: cv_url ?? '',
        cv_text: cv_text ?? '',
      })
      router.push(`/apply/${jobId}/apply?${params.toString()}`)
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Error inesperado.')
      setState('error')
    }
  }

  const isReady = file !== null && state === 'idle'
  const isUploading = state === 'uploading'

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-6">
      {/* Dropzone */}
      <div
        role="button"
        tabIndex={0}
        aria-label="Zona de carga de CV — haz clic o arrastra tu archivo PDF"
        onDrop={handleDrop}
        onDragOver={(e) => e.preventDefault()}
        onClick={() => inputRef.current?.click()}
        onKeyDown={(e) => e.key === 'Enter' && inputRef.current?.click()}
        className={`flex cursor-pointer flex-col items-center justify-center gap-3 rounded-xl border-2 border-dashed p-10 transition-colors focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2
          ${isReady
            ? 'border-green-400 bg-green-50'
            : state === 'error'
            ? 'border-red-300 bg-red-50'
            : 'border-gray-300 bg-gray-50 hover:border-blue-400 hover:bg-blue-50'
          }`}
      >
        <input
          ref={inputRef}
          type="file"
          accept="application/pdf"
          aria-label="Seleccionar archivo PDF"
          className="sr-only"
          onChange={handleFileChange}
        />

        {/* Ícono */}
        <svg aria-hidden="true" className={`h-10 w-10 ${isReady ? 'text-green-500' : 'text-gray-400'}`} fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={1.5}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M19.5 14.25v-2.625a3.375 3.375 0 00-3.375-3.375h-1.5A1.125 1.125 0 0113.5 7.125v-1.5a3.375 3.375 0 00-3.375-3.375H8.25m6.75 12-3-3m0 0-3 3m3-3v6m-1.5-15H5.625c-.621 0-1.125.504-1.125 1.125v17.25c0 .621.504 1.125 1.125 1.125h12.75c.621 0 1.125-.504 1.125-1.125V11.25a9 9 0 00-9-9z" />
        </svg>

        {file ? (
          <div className="text-center">
            <p className="text-sm font-medium text-green-700">{file.name}</p>
            <p className="text-xs text-green-600">{(file.size / 1024).toFixed(0)} KB</p>
          </div>
        ) : (
          <div className="text-center">
            <p className="text-sm font-medium text-gray-700">
              Arrastra tu CV aquí o <span className="text-blue-600 underline">haz clic para seleccionar</span>
            </p>
            <p className="mt-1 text-xs text-gray-400">Solo PDF · Máximo 5 MB</p>
          </div>
        )}
      </div>

      {/* Mensaje de error — AC08.1 y AC08.2 */}
      {error && (
        <div role="alert" className="rounded-md border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-700">
          {error}
        </div>
      )}

      {/* Botón continuar */}
      <button
        type="submit"
        disabled={!isReady || isUploading}
        aria-label="Continuar con el CV seleccionado"
        className="w-full rounded-lg bg-blue-600 px-6 py-3 text-sm font-semibold text-white transition-colors hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 disabled:cursor-not-allowed disabled:opacity-40"
      >
        {isUploading ? 'Procesando CV...' : 'Continuar →'}
      </button>
    </form>
  )
}
