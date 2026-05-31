'use client'

import Link from 'next/link'
import { usePathname } from 'next/navigation'

const NAV_ITEMS = [
  { href: '/dashboard', label: 'Dashboard',  ariaLabel: 'Ir al dashboard'        },
  { href: '/jobs/new',  label: 'Vacantes',   ariaLabel: 'Crear nueva vacante'     },
  { href: '/profile',  label: 'Perfil',     ariaLabel: 'Ir al perfil'            },
  { href: '/admin',    label: 'Admin',      ariaLabel: 'Configuración admin'     },
]

export default function NavLinks() {
  const pathname = usePathname()

  return (
    <nav className="flex items-center gap-1">
      {NAV_ITEMS.map(({ href, label, ariaLabel }) => {
        const isActive =
          href === '/dashboard'
            ? pathname === '/dashboard'
            : pathname.startsWith(href)

        return (
          <Link
            key={href}
            href={href}
            aria-label={ariaLabel}
            aria-current={isActive ? 'page' : undefined}
            className={[
              'rounded-md px-3 py-1.5 text-sm transition-colors duration-150',
              isActive
                ? 'bg-primary/10 font-medium text-primary'
                : 'text-muted-foreground hover:bg-muted hover:text-foreground',
            ].join(' ')}
          >
            {label}
          </Link>
        )
      })}
    </nav>
  )
}
