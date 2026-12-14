import { useEffect, useState } from 'react'
import ErrorMessage from '../../components/common/ErrorMessage.jsx'
import Loader from '../../components/common/Loader.jsx'
import { getAdminOrders, updateOrderStatus } from '../../services/adminService.js'
import { ORDER_STATUSES } from '../../utils/constants.js'
import formatPrice from '../../utils/formatPrice.js'

export default function ManageOrdersPage() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  const load = async () => {
    setLoading(true)
    try {
      const data = await getAdminOrders()
      setOrders(data.items || [])
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    load()
  }, [])

  const handleStatusChange = async (orderId, status) => {
    try {
      const updated = await updateOrderStatus(orderId, status)
      setOrders((prev) => prev.map((o) => (o.id === orderId ? updated : o)))
    } catch (err) {
      setError(err.message)
    }
  }

  if (loading) return <Loader />

  return (
    <div className="space-y-4">
      <h1 className="text-2xl font-bold text-gray-900">Manage Orders</h1>
      {error && <ErrorMessage message={error} />}

      {!orders.length ? (
        <div className="rounded-xl border border-dashed border-gray-300 bg-white p-8 text-center text-sm text-gray-500">
          No orders have been placed yet.
        </div>
      ) : (
        <div className="overflow-x-auto rounded-xl border border-gray-200 bg-white">
          <table className="w-full text-left text-sm">
            <thead className="border-b bg-gray-50 text-xs uppercase text-gray-500">
              <tr>
                <th className="p-3">Order</th>
                <th className="p-3">Customer</th>
                <th className="p-3">Total</th>
                <th className="p-3">Payment</th>
                <th className="p-3">Status</th>
              </tr>
            </thead>
            <tbody className="divide-y">
              {orders.map((order) => (
                <tr key={order.id}>
                  <td className="p-3 font-mono text-xs">{order.id.slice(-8).toUpperCase()}</td>
                  <td className="p-3">{order.shipping_address?.full_name}</td>
                  <td className="p-3 font-semibold">{formatPrice(order.total)}</td>
                  <td className="p-3 text-xs uppercase text-gray-500">
                    {order.payment_method} ({order.payment_status})
                  </td>
                  <td className="p-3">
                    <select
                      value={order.status}
                      onChange={(e) => handleStatusChange(order.id, e.target.value)}
                      className="rounded-lg border border-gray-300 bg-white px-2.5 py-1 text-xs capitalize"
                    >
                      {ORDER_STATUSES.map((st) => (
                        <option key={st} value={st}>
                          {st}
                        </option>
                      ))}
                    </select>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  )
}
