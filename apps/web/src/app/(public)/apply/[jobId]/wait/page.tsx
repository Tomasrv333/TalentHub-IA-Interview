import WaitingRoom from '@/components/organisms/WaitingRoom'

interface WaitPageProps {
  params: Promise<{ jobId: string }>
  searchParams: Promise<{ candidateId?: string }>
}

export const metadata = { title: 'Verifica tu micrófono — Aura Interviewer' }

export default async function WaitPage({ params, searchParams }: WaitPageProps) {
  const { jobId } = await params
  const { candidateId = '' } = await searchParams

  return <WaitingRoom jobId={jobId} candidateId={candidateId} />
}
