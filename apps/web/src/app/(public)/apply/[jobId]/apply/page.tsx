import CandidateForm from '@/components/organisms/CandidateForm'

interface ApplyPageProps {
  params: Promise<{ jobId: string }>
  searchParams: Promise<{ cv_url?: string; cv_text?: string }>
}

export const metadata = { title: 'Tus datos — Aura Interviewer' }

export default async function ApplyPage({ params, searchParams }: ApplyPageProps) {
  const { jobId } = await params
  const { cv_url = '', cv_text = '' } = await searchParams

  return (
    <div className="min-h-screen bg-gray-50 px-4 py-12">
      <div className="mx-auto max-w-md">
        {/* Progreso visual */}
        <div className="mb-8 flex items-center justify-center gap-2 text-xs text-gray-400">
          <span className="text-green-600">✓ 1. CV</span>
          <span>→</span>
          <span className="font-semibold text-blue-600">2. Datos</span>
          <span>→</span>
          <span>3. Entrevista</span>
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-8 shadow-sm">
          <h1 className="text-xl font-bold text-gray-900">Tus datos de contacto</h1>
          <p className="mt-2 text-sm text-gray-500">
            Necesitamos tu nombre y email para enviarte los resultados de la entrevista.
          </p>
          <div className="mt-6">
            <CandidateForm jobId={jobId} cvUrl={cv_url} cvText={cv_text} />
          </div>
        </div>
      </div>
    </div>
  )
}
