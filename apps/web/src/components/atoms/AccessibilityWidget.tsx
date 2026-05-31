'use client'

import { useEffect, useRef, useState } from 'react'
import { Accessibility, X, ChevronDown } from 'lucide-react'

/* ── Types ──────────────────────────────────────────────── */

type FontSize  = 'sm' | 'default' | 'lg' | 'xl'
type Zoom      = '100' | '110' | '125' | '150'
type Contrast  = 'default' | 'high'
type Colorblind = 'none' | 'deuteranopia' | 'protanopia' | 'tritanopia'
type FontFamily = 'geist' | 'opendyslexic'
type Spacing   = 'default' | 'relaxed' | 'wide'

interface A11ySettings {
  fontSize:   FontSize
  zoom:       Zoom
  contrast:   Contrast
  colorblind: Colorblind
  font:       FontFamily
  spacing:    Spacing
}

const STORAGE_KEY = 'aura-a11y-settings'

const DEFAULT_SETTINGS: A11ySettings = {
  fontSize:   'default',
  zoom:       '100',
  contrast:   'default',
  colorblind: 'none',
  font:       'geist',
  spacing:    'default',
}

/* ── Helpers ────────────────────────────────────────────── */

function loadFromStorage(): A11ySettings {
  try {
    const raw = localStorage.getItem(STORAGE_KEY)
    if (!raw) return DEFAULT_SETTINGS
    return { ...DEFAULT_SETTINGS, ...JSON.parse(raw) }
  } catch {
    return DEFAULT_SETTINGS
  }
}

function applyToHtml(s: A11ySettings) {
  const html = document.documentElement
  html.dataset.a11yFontSize   = s.fontSize
  html.dataset.a11yZoom       = s.zoom
  html.dataset.a11yContrast   = s.contrast
  html.dataset.a11yColorblind = s.colorblind
  html.dataset.a11yFont       = s.font
  html.dataset.a11ySpacing    = s.spacing

  /* OpenDyslexic font — injected on demand, removed when not needed */
  const existing = document.getElementById('od-font')
  if (s.font === 'opendyslexic' && !existing) {
    const link = document.createElement('link')
    link.id   = 'od-font'
    link.rel  = 'stylesheet'
    link.href = 'https://cdn.jsdelivr.net/npm/open-dyslexic@latest/open-dyslexic-regular.css'
    document.head.appendChild(link)
  } else if (s.font !== 'opendyslexic' && existing) {
    existing.remove()
  }

  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(s))
  } catch { /* storage full or blocked — silent */ }
}

/* ── Sub-components ─────────────────────────────────────── */

function ControlLabel({ children }: { children: React.ReactNode }) {
  return (
    <p className="mb-1.5 text-xs font-semibold uppercase tracking-wider text-muted-foreground">
      {children}
    </p>
  )
}

function ToggleGroup<T extends string>({
  value,
  options,
  onChange,
  'aria-label': ariaLabel,
}: {
  value: T
  options: { label: string; value: T }[]
  onChange: (v: T) => void
  'aria-label': string
}) {
  return (
    <div role="group" aria-label={ariaLabel} className="flex gap-1 flex-wrap">
      {options.map((opt) => (
        <button
          key={opt.value}
          type="button"
          aria-pressed={value === opt.value}
          onClick={() => onChange(opt.value)}
          className={[
            'rounded-md px-2.5 py-1 text-xs font-medium transition-colors',
            value === opt.value
              ? 'bg-primary text-primary-foreground'
              : 'bg-muted text-muted-foreground hover:bg-primary/10 hover:text-foreground',
          ].join(' ')}
        >
          {opt.label}
        </button>
      ))}
    </div>
  )
}

/* ── Main component ─────────────────────────────────────── */

export default function AccessibilityWidget() {
  const [open, setOpen]       = useState(false)
  const [settings, setSettings] = useState<A11ySettings>(DEFAULT_SETTINGS)
  const panelRef  = useRef<HTMLDivElement>(null)
  const triggerRef = useRef<HTMLButtonElement>(null)

  /* Restore settings on mount */
  useEffect(() => {
    const stored = loadFromStorage()
    setSettings(stored)
    applyToHtml(stored)
  }, [])

  /* Close on Escape + focus trap */
  useEffect(() => {
    if (!open) return

    const handleKey = (e: KeyboardEvent) => {
      if (e.key === 'Escape') {
        setOpen(false)
        triggerRef.current?.focus()
        return
      }
      if (e.key === 'Tab' && panelRef.current) {
        const focusable = panelRef.current.querySelectorAll<HTMLElement>(
          'button, input, select, [tabindex]:not([tabindex="-1"])'
        )
        const first = focusable[0]
        const last  = focusable[focusable.length - 1]
        if (e.shiftKey && document.activeElement === first) {
          e.preventDefault()
          last.focus()
        } else if (!e.shiftKey && document.activeElement === last) {
          e.preventDefault()
          first.focus()
        }
      }
    }

    document.addEventListener('keydown', handleKey)
    /* Move focus into panel on open */
    setTimeout(() => {
      const first = panelRef.current?.querySelector<HTMLElement>(
        'button, input, select'
      )
      first?.focus()
    }, 50)

    return () => document.removeEventListener('keydown', handleKey)
  }, [open])

  /* Close on outside click */
  useEffect(() => {
    if (!open) return
    const handleClick = (e: MouseEvent) => {
      if (
        panelRef.current  && !panelRef.current.contains(e.target as Node) &&
        triggerRef.current && !triggerRef.current.contains(e.target as Node)
      ) {
        setOpen(false)
      }
    }
    document.addEventListener('mousedown', handleClick)
    return () => document.removeEventListener('mousedown', handleClick)
  }, [open])

  function update<K extends keyof A11ySettings>(key: K, value: A11ySettings[K]) {
    const next = { ...settings, [key]: value }
    setSettings(next)
    applyToHtml(next)
  }

  function reset() {
    setSettings(DEFAULT_SETTINGS)
    applyToHtml(DEFAULT_SETTINGS)
  }

  return (
    <>
      {/* Floating trigger */}
      <button
        ref={triggerRef}
        type="button"
        aria-expanded={open}
        aria-controls="a11y-panel"
        aria-label="Opciones de accesibilidad"
        onClick={() => setOpen((v) => !v)}
        className={[
          'fixed bottom-6 right-6 z-50 flex size-12 items-center justify-center rounded-full shadow-lg transition-all duration-200',
          'glass-dark border border-border/30 text-foreground',
          'hover:scale-105 hover:shadow-xl focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2',
          open ? 'rotate-12 scale-105' : '',
        ].join(' ')}
      >
        <Accessibility className="size-5" aria-hidden="true" />
      </button>

      {/* Panel */}
      {open && (
        <div
          ref={panelRef}
          id="a11y-panel"
          role="dialog"
          aria-label="Panel de accesibilidad"
          aria-modal="false"
          className="fixed bottom-22 right-6 z-50 w-76 animate-fade-in-up rounded-2xl border-diffused shadow-2xl shadow-black/20"
          style={{
            background: 'var(--surface-glass)',
            backdropFilter: 'blur(20px) saturate(1.6)',
            WebkitBackdropFilter: 'blur(20px) saturate(1.6)',
          }}
        >
          {/* Header */}
          <div className="flex items-center justify-between border-b border-border/30 px-4 py-3">
            <h2 className="text-sm font-semibold text-foreground">Accesibilidad</h2>
            <div className="flex items-center gap-1">
              <button
                type="button"
                onClick={reset}
                className="rounded-md px-2 py-0.5 text-xs text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
                aria-label="Restablecer configuración de accesibilidad"
              >
                Restablecer
              </button>
              <button
                type="button"
                onClick={() => setOpen(false)}
                aria-label="Cerrar panel de accesibilidad"
                className="ml-1 rounded-md p-1 text-muted-foreground hover:text-foreground hover:bg-muted transition-colors"
              >
                <X className="size-3.5" aria-hidden="true" />
              </button>
            </div>
          </div>

          {/* Controls */}
          <div className="space-y-4 p-4">

            {/* Font size */}
            <div>
              <ControlLabel>Tamaño de texto</ControlLabel>
              <ToggleGroup
                aria-label="Tamaño de texto"
                value={settings.fontSize}
                onChange={(v) => update('fontSize', v)}
                options={[
                  { label: 'A-',  value: 'sm'      },
                  { label: 'A',   value: 'default'  },
                  { label: 'A+',  value: 'lg'       },
                  { label: 'A²',  value: 'xl'       },
                ]}
              />
            </div>

            {/* Zoom */}
            <div>
              <ControlLabel>Zoom de página</ControlLabel>
              <ToggleGroup
                aria-label="Zoom de página"
                value={settings.zoom}
                onChange={(v) => update('zoom', v)}
                options={[
                  { label: '100%', value: '100' },
                  { label: '110%', value: '110' },
                  { label: '125%', value: '125' },
                  { label: '150%', value: '150' },
                ]}
              />
            </div>

            {/* Contrast */}
            <div>
              <ControlLabel>Contraste</ControlLabel>
              <ToggleGroup
                aria-label="Nivel de contraste"
                value={settings.contrast}
                onChange={(v) => update('contrast', v)}
                options={[
                  { label: 'Estándar',      value: 'default' },
                  { label: 'Alto contraste', value: 'high'   },
                ]}
              />
            </div>

            {/* Colorblind filter */}
            <div>
              <ControlLabel>Filtro de color</ControlLabel>
              <div className="relative">
                <select
                  value={settings.colorblind}
                  onChange={(e) => update('colorblind', e.target.value as Colorblind)}
                  aria-label="Filtro para daltonismo"
                  className="w-full appearance-none rounded-lg border border-input bg-card px-3 py-1.5 text-xs text-foreground focus:outline-none focus:ring-2 focus:ring-ring/50 pr-7"
                >
                  <option value="none">Ninguno</option>
                  <option value="deuteranopia">Deuteranopía (rojo-verde)</option>
                  <option value="protanopia">Protanopía (rojo)</option>
                  <option value="tritanopia">Tritanopía (azul-amarillo)</option>
                </select>
                <ChevronDown className="pointer-events-none absolute right-2 top-1/2 size-3.5 -translate-y-1/2 text-muted-foreground" aria-hidden="true" />
              </div>
            </div>

            {/* Font family */}
            <div>
              <ControlLabel>Fuente de lectura</ControlLabel>
              <ToggleGroup
                aria-label="Fuente tipográfica"
                value={settings.font}
                onChange={(v) => update('font', v)}
                options={[
                  { label: 'Geist',         value: 'geist'         },
                  { label: 'OpenDyslexic',  value: 'opendyslexic'  },
                ]}
              />
            </div>

            {/* Text spacing */}
            <div>
              <ControlLabel>Espaciado de texto</ControlLabel>
              <ToggleGroup
                aria-label="Espaciado entre letras y líneas"
                value={settings.spacing}
                onChange={(v) => update('spacing', v)}
                options={[
                  { label: 'Estándar', value: 'default' },
                  { label: 'Relajado', value: 'relaxed' },
                  { label: 'Amplio',   value: 'wide'    },
                ]}
              />
            </div>

          </div>
        </div>
      )}
    </>
  )
}
