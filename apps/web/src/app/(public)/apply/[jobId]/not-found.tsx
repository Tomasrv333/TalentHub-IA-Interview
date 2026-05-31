export default function JobNotFound() {
  return (
    <div className="flex min-h-screen items-center justify-center bg-gray-50 px-4">
      <div className="text-center">
        <p className="text-5xl font-bold text-gray-200">404</p>
        <h1 className="mt-4 text-xl font-semibold text-gray-800">Vacante no disponible</h1>
        <p className="mt-2 text-sm text-gray-500">
          Esta vacante no existe, ya fue cerrada o el enlace es incorrecto.
        </p>
      </div>
    </div>
  )
}
