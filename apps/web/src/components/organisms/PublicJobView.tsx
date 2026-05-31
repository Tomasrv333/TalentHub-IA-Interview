import Link from 'next/link'
import Image from 'next/image'
import type { PublicJobData } from '@/app/(public)/apply/[jobId]/page'

interface PublicJobViewProps {
  job: PublicJobData
}

const LANGUAGE_LABEL: Record<string, string> = {
  es: 'Español',
  en: 'English',
}

export default function PublicJobView({ job }: PublicJobViewProps) {
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header con branding de empresa */}
      <header className="border-b border-gray-200 bg-white">
        <div className="mx-auto flex max-w-3xl items-center gap-3 px-4 py-4">
          {job.logo_url && (
            <Image
              src={job.logo_url}
              alt={`Logo de ${job.company_name}`}
              width={40}
              height={40}
              className="rounded-md object-contain"
            />
          )}
          <span className="text-sm font-medium text-gray-700">
            {job.company_name || 'Entrevista de trabajo'}
          </span>
        </div>
      </header>

      {/* Contenido principal */}
      <main className="mx-auto max-w-3xl px-4 py-10">
        <div className="rounded-xl border border-gray-200 bg-white p-8 shadow-sm">
          {/* Idioma de la entrevista */}
          <div className="mb-4">
            <span className="inline-flex items-center rounded-full bg-blue-50 px-3 py-1 text-xs font-medium text-blue-700">
              Entrevista en {LANGUAGE_LABEL[job.language] ?? job.language}
            </span>
          </div>

          {/* Título */}
          <h1 className="text-2xl font-bold text-gray-900">{job.title}</h1>

          {/* Descripción */}
          <div className="mt-4">
            <h2 className="text-sm font-semibold uppercase tracking-wide text-gray-500">
              Descripción del puesto
            </h2>
            <p className="mt-2 whitespace-pre-wrap text-sm leading-relaxed text-gray-700">
              {job.description}
            </p>
          </div>

          {/* Stack tecnológico */}
          <div className="mt-6">
            <h2 className="text-sm font-semibold uppercase tracking-wide text-gray-500">
              Stack tecnológico requerido
            </h2>
            <div className="mt-2 flex flex-wrap gap-2">
              {job.tech_stack.split(',').map((tech) => (
                <span
                  key={tech.trim()}
                  className="rounded-full bg-gray-100 px-3 py-1 text-xs font-medium text-gray-700"
                >
                  {tech.trim()}
                </span>
              ))}
            </div>
          </div>

          {/* Cómo funciona la entrevista */}
          <div className="mt-8 rounded-lg bg-blue-50 p-4">
            <h2 className="text-sm font-semibold text-blue-800">¿Cómo funciona la entrevista IA?</h2>
            <ul className="mt-2 space-y-1 text-xs text-blue-700">
              <li>• Sube tu CV en formato PDF</li>
              <li>• La IA analizará tu perfil y generará preguntas personalizadas</li>
              <li>• Responde oralmente (5 preguntas en total)</li>
              <li>• Recibirás un análisis detallado de tus respuestas</li>
            </ul>
          </div>

          {/* CTA principal — AC07.2 */}
          <div className="mt-8">
            <Link
              href={`/apply/${job.id}/cv`}
              aria-label="Aplicar e iniciar entrevista"
              className="block w-full rounded-lg bg-blue-600 px-6 py-3.5 text-center text-sm font-semibold text-white transition-colors hover:bg-blue-700 focus:outline-none focus:ring-2 focus:ring-blue-500 focus:ring-offset-2"
            >
              Aplicar e Iniciar Entrevista →
            </Link>
            <p className="mt-3 text-center text-xs text-gray-400">
              El proceso toma aproximadamente 15–20 minutos
            </p>
          </div>
        </div>
      </main>
    </div>
  )
}
