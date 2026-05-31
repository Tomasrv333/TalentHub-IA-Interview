import InterviewConsole from '@/components/organisms/InterviewConsole'

interface InterviewPageProps {
  params: Promise<{ jobId: string }>
  searchParams: Promise<{ candidateId?: string }>
}

export const metadata = { title: 'Entrevista en curso — Aura Interviewer' }

export default async function InterviewPage({ params, searchParams }: InterviewPageProps) {
  const { jobId } = await params
  const { candidateId = '' } = await searchParams
  return <InterviewConsole jobId={jobId} candidateId={candidateId} />
}
