import { Navigate, Outlet, useLocation } from 'react-router-dom'
import Loader from '../components/common/Loader.jsx'
import useAuth from '../hooks/useAuth.js'

export default function ProtectedRoute() {
  const { isAuthenticated, loading } = useAuth()
  const location = useLocation()

  if (loading) return <Loader />
  if (!isAuthenticated) {
    return <Navigate to="/login" replace state={{ from: location }} />
  }
  return <Outlet />
}
