import { useEffect, useState } from 'react'
import ErrorMessage from '../../components/common/ErrorMessage.jsx'
import Loader from '../../components/common/Loader.jsx'
import { getAdminStats } from '../../services/adminService.js'
import formatPrice from '../../utils/formatPrice.js'

export default function DashboardPage() {
  const [stats, setStats] = useState(null)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    getAdminStats()
      .then((data) => active && setStats(data))
      .catch((err) => active && setError(err.message))
    return () => {
      active = false
    }
  }, [])

  if (error) return <ErrorMessage message={error} />
  if (!stats) return <Loader />

  const cards = [
    { label: 'Total Revenue', value: formatPrice(stats.total_revenue) },
    { label: 'Total Orders', value: stats.total_orders },
    { label: 'Pending Orders', value: stats.pending_orders },
    { label: 'Catalog Products', value: stats.total_products },
    { label: 'Registered Users', value: stats.total_users },
  ]

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Admin Dashboard</h1>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
        {cards.map((card) => (
          <div key={card.label} className="rounded-xl border border-gray-200 bg-white p-5 shadow-xs">
            <p className="text-xs font-medium uppercase tracking-wide text-gray-500">{card.label}</p>
            <p className="mt-2 text-2xl font-bold text-gray-900">{card.value}</p>
          </div>
        ))}
      </div>
    </div>
  )
}
