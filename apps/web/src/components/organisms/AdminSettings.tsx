'use client'

import { useState } from 'react'
import { Button } from '@/components/ui/button'

interface Setting {
  key: string
  value: string
  description: string | null
}

interface AdminSettingsProps {
  initialSettings: Setting[]
}

const KEY_LABELS: Record<string, string> = {
  llm_temperature: 'Temperatura del LLM',
  interview_max_turns: 'Máximo de turnos',
  seed_questions_count: 'Preguntas semilla',
}

export default function AdminSettings({ initialSettings }: AdminSettingsProps) {
  const [settings, setSettings] = useState(initialSettings)
  const [saving, setSaving] = useState<string | null>(null)
  const [saved, setSaved] = useState<string | null>(null)
  const [errors, setErrors] = useState<Record<string, string>>({})

  async function handleSave(key: string, value: string) {
    setSaving(key)
    setErrors(prev => ({ ...prev, [key]: '' }))

    try {
      const apiUrl = process.env.NEXT_PUBLIC_API_URL ?? 'http://localhost:8000'
      const res = await fetch(`${apiUrl}/api/v1/admin/settings/${key}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ value }),
        credentials: 'include',
      })

      if (!res.ok) {
        const body = await res.json().catch(() => ({}))
        throw new Error(body?.errors?.[0] ?? 'Error al guardar.')
      }

      const body = await res.json()
      setSettings(prev => prev.map(s => s.key === key ? { ...s, value: body.data.value } : s))
      setSaved(key)
      setTimeout(() => setSaved(null), 2000)
    } catch (err) {
      setErrors(prev => ({ ...prev, [key]: err instanceof Error ? err.message : 'Error' }))
    } finally {
      setSaving(null)
    }
  }

  return (
    <div className="flex flex-col gap-4">
      {settings.map((setting) => (
        <SettingRow
          key={setting.key}
          setting={setting}
          label={KEY_LABELS[setting.key] ?? setting.key}
          isSaving={saving === setting.key}
          isSaved={saved === setting.key}
          error={errors[setting.key]}
          onSave={(value) => handleSave(setting.key, value)}
        />
      ))}
    </div>
  )
}

function SettingRow({
  setting, label, isSaving, isSaved, error, onSave,
}: {
  setting: Setting
  label: string
  isSaving: boolean
  isSaved: boolean
  error?: string
  onSave: (value: string) => void
}) {
  const [value, setValue] = useState(setting.value)

  return (
    <div className="rounded-xl border border-border bg-card p-5 shadow-sm">
      <div className="flex items-start justify-between gap-4">
        <div className="flex-1">
          <label htmlFor={setting.key} className="text-sm font-semibold text-foreground">
            {label}
          </label>
          {setting.description && (
            <p className="mt-0.5 text-xs text-muted-foreground">{setting.description}</p>
          )}
          <input
            id={setting.key}
            type="text"
            value={value}
            onChange={e => setValue(e.target.value)}
            aria-label={label}
            className="mt-2 w-full rounded-lg border border-input bg-background px-3 py-2 text-sm text-foreground focus:border-primary focus:outline-none focus:ring-2 focus:ring-primary/30 transition-shadow duration-150"
          />
          {error && <p className="mt-1 text-xs text-destructive">{error}</p>}
        </div>
        <Button
          onClick={() => onSave(value)}
          disabled={isSaving || value === setting.value}
          variant={isSaved ? 'secondary' : 'default'}
          size="sm"
          aria-label={`Guardar ${label}`}
          className="mt-6 shrink-0"
        >
          {isSaving ? 'Guardando...' : isSaved ? '✓ Guardado' : 'Guardar'}
        </Button>
      </div>
    </div>
  )
}
