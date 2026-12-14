import { Link, Outlet } from 'react-router-dom'

export default function AuthLayout() {
  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-gray-50 px-4 py-12">
      <Link to="/" className="mb-6 flex items-center gap-2 text-2xl font-bold text-indigo-700">
        <span>🛍️</span>
        <span>Shopping Copilot</span>
      </Link>
      <div className="w-full max-w-md rounded-2xl border border-gray-200 bg-white p-6 shadow-sm">
        <Outlet />
      </div>
    </div>
  )
}
