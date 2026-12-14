import { Navigate, Outlet } from 'react-router-dom'
import Loader from '../components/common/Loader.jsx'
import useAuth from '../hooks/useAuth.js'

export default function AdminRoute() {
  const { isAuthenticated, isAdmin, loading } = useAuth()

  if (loading) return <Loader />
  if (!isAuthenticated) return <Navigate to="/login" replace />
  if (!isAdmin) return <Navigate to="/" replace />
  return <Outlet />
}
