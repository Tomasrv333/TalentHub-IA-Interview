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
      className="rounded-md border border-gray-300 px-3 py-1.5 text-sm font-medium text-gray-700 transition-colors hover:bg-gray-100 focus:outline-none focus:ring-2 focus:ring-gray-400 focus:ring-offset-1 active:bg-gray-200 disabled:cursor-not-allowed disabled:opacity-50"
    >
      {isPending ? 'Cerrando...' : 'Cerrar sesión'}
    </button>
  )
}
