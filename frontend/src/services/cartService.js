import apiClient from './apiClient.js'

export async function getCart() {
  const { data } = await apiClient.get('/cart')
  return data
}

export async function addCartItem(productId, quantity = 1) {
  const { data } = await apiClient.post('/cart/items', { product_id: productId, quantity })
  return data
}

export async function updateCartItem(productId, quantity) {
  const { data } = await apiClient.patch(`/cart/items/${encodeURIComponent(productId)}`, { quantity })
  return data
}

export async function removeCartItem(productId) {
  const { data } = await apiClient.delete(`/cart/items/${encodeURIComponent(productId)}`)
  return data
}

export async function clearCart() {
  const { data } = await apiClient.delete('/cart')
  return data
}
