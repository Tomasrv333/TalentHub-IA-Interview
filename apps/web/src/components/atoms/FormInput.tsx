import { InputHTMLAttributes } from 'react'

interface FormInputProps extends InputHTMLAttributes<HTMLInputElement> {
  hasError?: boolean
}

export default function FormInput({ hasError = false, className = '', ...props }: FormInputProps) {
  return (
    <input
      {...props}
      className={[
        'w-full rounded-md border px-3 py-2 text-sm outline-none transition-colors',
        'bg-white text-gray-900 placeholder:text-gray-400',
        'focus:ring-2 focus:ring-offset-1',
        hasError
          ? 'border-red-500 focus:ring-red-400'
          : 'border-gray-300 focus:border-blue-500 focus:ring-blue-400',
        props.disabled ? 'cursor-not-allowed opacity-50' : '',
        className,
      ]
        .filter(Boolean)
        .join(' ')}
    />
  )
}
