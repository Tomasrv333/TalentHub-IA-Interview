'use client'

import { logout } from '@/app/(dashboard)/actions'
import { useTransition } from 'react'

export default function LogoutButton() {
  const [isPending, startTransition] = useTransition()

  return (
    <button
      onClick={() => startTransition(() => logout())}
      disabled={isPending}
      aria-label="Cerrar sesión"
      className="rounded-lg border border-border px-3 py-1.5 text-sm font-medium text-foreground/80 transition-colors hover:bg-muted hover:text-foreground focus:outline-none focus:ring-2 focus:ring-ring/50 focus:ring-offset-1 active:bg-muted/80 disabled:cursor-not-allowed disabled:opacity-50"
    >
      {isPending ? 'Cerrando...' : 'Cerrar sesión'}
    </button>
  )
}
