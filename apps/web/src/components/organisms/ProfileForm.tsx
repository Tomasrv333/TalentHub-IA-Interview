'use client'

import { useRef, useState, useTransition } from 'react'
import { updateProfile } from '@/app/(dashboard)/profile/actions'
import { Button } from '@/components/ui/button'

interface ProfileFormProps {
  initialCompanyName: string
  initialLogoUrl: string | null
}

const inputClass =
  'rounded-lg border border-input bg-card px-3 py-2 text-sm text-foreground focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/30 disabled:opacity-50 transition-shadow duration-150'

export default function ProfileForm({ initialCompanyName, initialLogoUrl }: ProfileFormProps) {
  const [isPending, startTransition] = useTransition()
  const [status, setStatus] = useState<'idle' | 'success' | 'error'>('idle')
  const [errorMsg, setErrorMsg] = useState<string | null>(null)
  const [logoPreview, setLogoPreview] = useState<string | null>(initialLogoUrl)
  const fileRef = useRef<HTMLInputElement>(null)

  function handleFileChange(e: React.ChangeEvent<HTMLInputElement>) {
    const file = e.target.files?.[0]
    if (file) setLogoPreview(URL.createObjectURL(file))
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
        <div role="status" className="rounded-lg border border-green-500/30 bg-green-500/10 px-4 py-3 text-sm text-green-600 dark:text-green-400">
          Perfil guardado correctamente.
        </div>
      )}

      {status === 'error' && (
        <div role="alert" className="rounded-lg border border-destructive/30 bg-destructive/10 px-4 py-3 text-sm text-destructive">
          {errorMsg ?? 'Error al guardar el perfil.'}
        </div>
      )}

      <div className="flex flex-col gap-1.5">
        <label htmlFor="company_name" className="text-sm font-medium text-foreground">
          Nombre de empresa
        </label>
        <input
          id="company_name" name="company_name" type="text"
          defaultValue={initialCompanyName}
          disabled={isPending} required aria-label="Nombre de empresa"
          className={`w-full ${inputClass}`}
        />
      </div>

      <div className="flex flex-col gap-1.5">
        <label htmlFor="logo" className="text-sm font-medium text-foreground">
          Logo de empresa
        </label>
        {logoPreview && (
          <img
            src={logoPreview}
            alt="Logo actual"
            aria-label="Logo actual"
            className="h-16 w-16 rounded-lg object-cover border border-border"
          />
        )}
        <input
          id="logo" name="logo" type="file"
          accept="image/png,image/jpeg,image/webp"
          disabled={isPending} ref={fileRef}
          onChange={handleFileChange}
          aria-label="Logo"
          className="text-sm text-muted-foreground file:mr-3 file:rounded-md file:border-0 file:bg-muted file:px-3 file:py-1.5 file:text-sm file:font-medium file:text-foreground hover:file:bg-muted/80 disabled:opacity-50"
        />
      </div>

      <Button
        type="submit" variant="gradient" size="lg"
        disabled={isPending}
        aria-label={isPending ? 'Guardando perfil' : 'Guardar perfil'}
        className="w-full"
      >
        {isPending ? 'Guardando...' : 'Guardar'}
      </Button>
    </form>
  )
}
