export interface LoginFormState {
  email: string
  password: string
  isLoading: boolean
  error: string | null
}

export interface AuthError {
  message: string
  status?: number
}
