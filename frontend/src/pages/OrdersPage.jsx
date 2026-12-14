import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import ErrorMessage from '../components/common/ErrorMessage.jsx'
import Loader from '../components/common/Loader.jsx'
import { getOrders } from '../services/orderService.js'
import formatPrice from '../utils/formatPrice.js'

export default function OrdersPage() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    let active = true
    getOrders()
      .then((res) => active && setOrders(res.items || []))
      .catch((err) => active && setError(err.message))
      .finally(() => active && setLoading(false))
    return () => {
      active = false
    }
  }, [])

  if (loading) return <Loader />
  if (error) return <ErrorMessage message={error} />

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Your Orders</h1>

      {!orders.length ? (
        <div className="rounded-2xl border border-dashed border-gray-300 bg-white p-10 text-center">
          <p className="text-gray-500">You haven't placed any orders yet.</p>
          <Link to="/products" className="mt-3 inline-block text-sm font-semibold text-indigo-600 hover:underline">
            Start Shopping →
          </Link>
        </div>
      ) : (
        <div className="space-y-4">
          {orders.map((order) => (
            <div key={order.id} className="rounded-xl border border-gray-200 bg-white p-5">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b pb-3">
                <div>
                  <p className="text-xs text-gray-500">Order #{order.id.slice(-8).toUpperCase()}</p>
                  <p className="text-xs text-gray-400">
                    {new Date(order.created_at).toLocaleString()} · {order.payment_method.toUpperCase()} ({order.payment_status})
                  </p>
                </div>
                <div className="flex items-center gap-3">
                  <span className="rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold capitalize text-indigo-700">
                    {order.status}
                  </span>
                  <span className="text-base font-bold text-gray-900">{formatPrice(order.total)}</span>
                </div>
              </div>

              <ul className="mt-3 space-y-1 text-sm text-gray-700">
                {order.items.map((item) => (
                  <li key={item.product_id} className="flex justify-between">
                    <span>
                      {item.title} × {item.quantity}
                    </span>
                    <span className="font-medium">{formatPrice(item.line_total)}</span>
                  </li>
                ))}
              </ul>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}
