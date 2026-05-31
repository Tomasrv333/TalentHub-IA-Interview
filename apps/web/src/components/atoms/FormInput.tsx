import { InputHTMLAttributes } from 'react'

interface FormInputProps extends InputHTMLAttributes<HTMLInputElement> {
  hasError?: boolean
}

export default function FormInput({ hasError = false, className = '', ...props }: FormInputProps) {
  return (
    <input
      {...props}
      className={[
        'w-full rounded-lg border px-3 py-2 text-sm outline-none',
        'bg-card text-foreground placeholder:text-muted-foreground',
        'transition-shadow duration-150',
        'focus:ring-2 focus:ring-offset-1',
        hasError
          ? 'border-destructive focus:ring-destructive/40'
          : 'border-input focus:border-primary focus:ring-primary/30',
        props.disabled ? 'cursor-not-allowed opacity-50' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    />
  )
}
