export const metadata = { title: 'Gracias por participar — Aura Interviewer' }

export default function ThanksPage() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gray-950 px-4 text-center text-white">
      <div className="mx-auto max-w-md">
        <div className="mx-auto mb-6 flex h-20 w-20 items-center justify-center rounded-full bg-green-900">
          <span aria-hidden="true" className="text-4xl">✓</span>
        </div>
        <h1 className="text-2xl font-bold">¡Entrevista completada!</h1>
        <p className="mt-3 text-sm leading-relaxed text-gray-400">
          Gracias por participar. Hemos registrado tus respuestas y el equipo de reclutamiento
          analizará tu evaluación. Te contactaremos pronto con los resultados.
        </p>
        <p className="mt-6 text-xs text-gray-600">Puedes cerrar esta ventana.</p>
      </div>
    </div>
  )
}
