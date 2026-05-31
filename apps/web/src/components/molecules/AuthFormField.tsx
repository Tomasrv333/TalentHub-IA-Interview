import { InputHTMLAttributes } from 'react'
import FormInput from '@/components/atoms/FormInput'

interface AuthFormFieldProps extends InputHTMLAttributes<HTMLInputElement> {
  id: string
  label: string
  error?: string
}

export default function AuthFormField({ id, label, error, ...inputProps }: AuthFormFieldProps) {
  return (
    <div className="flex flex-col gap-1.5">
      <label htmlFor={id} className="text-sm font-medium text-foreground">
        {label}
      </label>
      <FormInput id={id} hasError={!!error} aria-describedby={error ? `${id}-error` : undefined} {...inputProps} />
      {error && (
        <span id={`${id}-error`} className="text-xs text-destructive">
          {error}
        </span>
      )}
    </div>
  )
}
