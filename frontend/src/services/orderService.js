import apiClient from './apiClient.js'

export async function createOrder(payload) {
  const { data } = await apiClient.post('/orders', payload)
  return data
}

export async function getOrders() {
  const { data } = await apiClient.get('/orders')
  return data
}

export async function getOrder(orderId) {
  const { data } = await apiClient.get(`/orders/${encodeURIComponent(orderId)}`)
  return data
}

export async function createPaymentIntent(amount, currency = 'INR') {
  const { data } = await apiClient.post('/payments/intent', { amount, currency })
  return data
}

export async function confirmPaymentIntent(paymentIntentId, orderId = null) {
  const { data } = await apiClient.post('/payments/confirm', {
    payment_intent_id: paymentIntentId,
    order_id: orderId,
  })
  return data
}
