import apiClient from './apiClient.js'

export async function getAdminStats() {
  const { data } = await apiClient.get('/admin/stats')
  return data
}

export async function getAdminOrders() {
  const { data } = await apiClient.get('/admin/orders')
  return data
}

export async function updateOrderStatus(orderId, status) {
  const { data } = await apiClient.patch(`/admin/orders/${encodeURIComponent(orderId)}`, { status })
  return data
}

export async function createAdminProduct(payload) {
  const { data } = await apiClient.post('/products', payload)
  return data
}

export async function updateAdminProduct(productId, payload) {
  const { data } = await apiClient.patch(`/products/${encodeURIComponent(productId)}`, payload)
  return data
}

export async function deleteAdminProduct(productId) {
  const { data } = await apiClient.delete(`/products/${encodeURIComponent(productId)}`)
  return data
}
