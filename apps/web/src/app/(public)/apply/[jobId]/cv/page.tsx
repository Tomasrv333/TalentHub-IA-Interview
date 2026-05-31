import CvUploadForm from '@/components/organisms/CvUploadForm'

interface CvPageProps {
  params: Promise<{ jobId: string }>
}

export const metadata = { title: 'Sube tu CV — Aura Interviewer' }

export default async function CvPage({ params }: CvPageProps) {
  const { jobId } = await params

  return (
    <div className="min-h-screen bg-gray-50 px-4 py-12">
      <div className="mx-auto max-w-md">
        {/* Progreso visual */}
        <div className="mb-8 flex items-center justify-center gap-2 text-xs text-gray-400">
          <span className="font-semibold text-blue-600">1. CV</span>
          <span>→</span>
          <span>2. Datos</span>
          <span>→</span>
          <span>3. Entrevista</span>
        </div>

        <div className="rounded-xl border border-gray-200 bg-white p-8 shadow-sm">
          <h1 className="text-xl font-bold text-gray-900">Sube tu CV</h1>
          <p className="mt-2 text-sm text-gray-500">
            Necesitamos tu CV para personalizar las preguntas de la entrevista.
          </p>
          <div className="mt-6">
            <CvUploadForm jobId={jobId} />
          </div>
        </div>
      </div>
    </div>
  )
}
