import JobForm from '@/components/organisms/JobForm'

export default function NewJobPage() {
  return (
    <div className="max-w-2xl">
      <h1 className="mb-6 text-2xl font-bold text-gray-900">Nueva vacante</h1>
      <JobForm />
    </div>
  )
}
