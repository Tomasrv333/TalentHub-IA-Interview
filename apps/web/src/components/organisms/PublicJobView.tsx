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
    <div className="min-h-screen bg-background">
      {/* Header */}
      <header className="border-b border-border/50 bg-card/80 backdrop-blur-sm">
        <div className="mx-auto flex max-w-3xl items-center gap-3 px-4 py-4">
          {job.logo_url && (
            <Image
              src={job.logo_url}
              alt={`Logo de ${job.company_name}`}
              width={40}
              height={40}
              className="rounded-lg object-contain"
            />
          )}
          <span className="text-sm font-medium text-foreground/80">
            {job.company_name || 'Entrevista de trabajo'}
          </span>
        </div>
      </header>

      {/* Main content */}
      <main className="mx-auto max-w-3xl px-4 py-10">
        <div className="rounded-2xl border-diffused bg-card p-8 shadow-sm glass">
          {/* Language badge */}
          <div className="mb-4">
            <span className="inline-flex items-center rounded-full bg-primary/8 px-3 py-1 text-xs font-medium text-primary">
              Entrevista en {LANGUAGE_LABEL[job.language] ?? job.language}
            </span>
          </div>

          {/* Title */}
          <h1 className="text-2xl font-bold text-foreground">{job.title}</h1>

          {/* Description */}
          <div className="mt-4">
            <h2 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              Descripción del puesto
            </h2>
            <p className="mt-2 whitespace-pre-wrap text-sm leading-relaxed text-foreground/80">
              {job.description}
            </p>
          </div>

          {/* Tech stack */}
          <div className="mt-6">
            <h2 className="text-xs font-semibold uppercase tracking-wider text-muted-foreground">
              Stack tecnológico requerido
            </h2>
            <div className="mt-2 flex flex-wrap gap-2">
              {job.tech_stack.split(',').map((tech) => (
                <span
                  key={tech.trim()}
                  className="rounded-full bg-muted px-3 py-1 text-xs font-medium text-muted-foreground ring-1 ring-border"
                >
                  {tech.trim()}
                </span>
              ))}
            </div>
          </div>

          {/* How it works */}
          <div className="mt-8 rounded-xl border border-primary/20 bg-primary/6 p-4">
            <h2 className="text-sm font-semibold text-primary">¿Cómo funciona la entrevista IA?</h2>
            <ul className="mt-2 space-y-1 text-xs text-foreground/70">
              <li>• Sube tu CV en formato PDF</li>
              <li>• La IA analizará tu perfil y generará preguntas personalizadas</li>
              <li>• Responde oralmente (5 preguntas en total)</li>
              <li>• Recibirás un análisis detallado de tus respuestas</li>
            </ul>
          </div>

          {/* CTA */}
          <div className="mt-8">
            <Link
              href={`/apply/${job.id}/cv`}
              aria-label="Aplicar e iniciar entrevista"
              className="block w-full rounded-xl bg-gradient-to-r from-[oklch(0.491_0.293_293.1)] to-[oklch(0.482_0.254_264.4)] px-6 py-3.5 text-center text-sm font-semibold text-white transition-opacity hover:opacity-90 focus:outline-none focus:ring-2 focus:ring-ring/50 focus:ring-offset-2 glow-primary dark:from-[oklch(0.723_0.173_293.7)] dark:to-[oklch(0.636_0.161_264.4)]"
            >
              Aplicar e Iniciar Entrevista →
            </Link>
            <p className="mt-3 text-center text-xs text-muted-foreground">
              El proceso toma aproximadamente 15–20 minutos
            </p>
          </div>
        </div>
      </main>
    </div>
  )
}
