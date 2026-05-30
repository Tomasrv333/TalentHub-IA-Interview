'use client'

import { useRef, useState, useTransition } from 'react'
import { updateProfile } from '@/app/(dashboard)/profile/actions'

interface ProfileFormProps {
  initialCompanyName: string
  initialLogoUrl: string | null
}

export default function ProfileForm({ initialCompanyName, initialLogoUrl }: ProfileFormProps) {
  const [isPending, startTransition] = useTransition()
  const [status, setStatus] = useState<'idle' | 'success' | 'error'>('idle')
  const [errorMsg, setErrorMsg] = useState<string | null>(null)
  const [logoPreview, setLogoPreview] = useState<string | null>(initialLogoUrl)
  const fileRef = useRef<HTMLInputElement>(null)

  function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (file) {
      setLogoPreview(URL.createObjectURL(file))
    }
  }

  function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault()
    const formData = new FormData(e.currentTarget)
    setStatus('idle')
    setErrorMsg(null)

    startTransition(async () => {
      try {
        await updateProfile(formData)
        setStatus('success')
      } catch (err) {
        setStatus('error')
        setErrorMsg(err instanceof Error ? err.message : 'Error inesperado.')
      }
    })
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-6 max-w-lg" noValidate>
      {status === 'success' && (
        <div role="status" className="rounded-md bg-green-50 border border-green-200 px-4 py-3 text-sm text-green-700">
          Perfil guardado correctamente.
        </div>
      )}

      {status === 'error' && (
        <div role="alert" className="rounded-md bg-red-50 border border-red-200 px-4 py-3 text-sm text-red-700">
          {errorMsg ?? 'Error al guardar el perfil.'}
        </div>
      )}

      <div className="flex flex-col gap-1.5">
        <label htmlFor="company_name" className="text-sm font-medium text-gray-700">
          Nombre de empresa
        </label>
        <input
          id="company_name"
          name="company_name"
          type="text"
          defaultValue={initialCompanyName}
          disabled={isPending}
          required
          aria-label="Nombre de empresa"
          className="rounded-md border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-blue-500 disabled:opacity-50"
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="logo" className="text-sm font-medium text-gray-700">
          Logo de empresa
        </label>
        {logoPreview && (
          <img
            src={logoPreview}
            alt="Logo actual"
            aria-label="Logo actual"
            className="h-16 w-16 rounded-md object-cover border border-gray-200"
          />
        )}
        <input
          id="logo"
          name="logo"
          type="file"
          accept="image/png,image/jpeg,image/webp"
          disabled={isPending}
          ref={fileRef}
          onChange={handleFileChange}
          aria-label="Logo"
          className="text-sm text-gray-600 file:mr-3 file:rounded-md file:border-0 file:bg-gray-100 file:px-3 file:py-1.5 file:text-sm file:font-medium hover:file:bg-gray-200 disabled:opacity-50"
        />
      </div>

      <button
        type="submit"
        disabled={isPending}
        aria-label={isPending ? 'Guardando perfil' : 'Guardar perfil'}
        className="w-full rounded-md bg-blue-600 px-4 py-2.5 text-sm font-semibold text-white transition-colors hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2 active:bg-blue-800 disabled:cursor-not-allowed disabled:opacity-50"
      >
        {isPending ? 'Guardando...' : 'Guardar'}
      </button>
    </form>
  )
}
