export const metadata = { title: 'Preparando tu entrevista — Aura Interviewer' }

export default function WaitPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gray-50 px-4">
      <div className="mx-auto max-w-md text-center">
        {/* Ícono animado */}
        <div className="mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-full bg-blue-100">
          <svg
            aria-hidden="true"
            className="h-10 w-10 animate-pulse text-blue-600"
            fill="none"
            viewBox="0 0 24 24"
            stroke="currentColor"
            strokeWidth={1.5}
          >
            <path strokeLinecap="round" strokeLinejoin="round" d="M12 18.75a6 6 0 006-6v-1.5m-6 7.5a6 6 0 01-6-6v-1.5m6 7.5v3.75m-3.75 0h7.5M12 15.75a3 3 0 01-3-3V4.5a3 3 0 116 0v8.25a3 3 0 01-3 3z" />
          </svg>
        </div>

        <h1 className="text-2xl font-bold text-gray-900">
          ¡Tu entrevista está lista!
        </h1>
        <p className="mt-3 text-sm leading-relaxed text-gray-500">
          Estamos analizando tu CV y preparando preguntas personalizadas.
          En un momento comenzará la entrevista.
        </p>

        {/* Checklist de preparación — base para US11 */}
        <div className="mt-8 rounded-xl border border-gray-200 bg-white p-6 text-left shadow-sm">
          <h2 className="mb-4 text-sm font-semibold text-gray-700">Antes de comenzar:</h2>
          <ul className="space-y-3 text-sm text-gray-600">
            <li className="flex items-center gap-3">
              <span aria-hidden="true" className="flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-full bg-green-100 text-green-600 text-xs font-bold">✓</span>
              Busca un lugar tranquilo sin ruido de fondo
            </li>
            <li className="flex items-center gap-3">
              <span aria-hidden="true" className="flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-full bg-green-100 text-green-600 text-xs font-bold">✓</span>
              Asegúrate de tener buena conexión a internet
            </li>
            <li className="flex items-center gap-3">
              <span aria-hidden="true" className="flex h-6 w-6 flex-shrink-0 items-center justify-center rounded-full bg-yellow-100 text-yellow-600 text-xs font-bold">!</span>
              Necesitarás acceso a tu micrófono
            </li>
          </ul>
        </div>

        <p className="mt-6 text-xs text-gray-400">
          La entrevista consta de 5 preguntas · ~15–20 minutos
        </p>
      </div>
    </div>
  )
}
