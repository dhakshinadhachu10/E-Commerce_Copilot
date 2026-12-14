import apiClient from './apiClient.js'

export async function registerUser(payload) {
  const { data } = await apiClient.post('/auth/register', payload)
  return data
}

export async function loginUser(payload) {
  const { data } = await apiClient.post('/auth/login', payload)
  return data
}

export async function refreshAuthToken(refreshToken) {
  const { data } = await apiClient.post('/auth/refresh', { refresh_token: refreshToken })
  return data
}

export async function getCurrentUser() {
  const { data } = await apiClient.get('/auth/me')
  return data
}

export async function updateProfile(payload) {
  const { data } = await apiClient.patch('/users/profile', payload)
  return data
}

export async function getWishlist() {
  const { data } = await apiClient.get('/wishlist')
  return data
}

export async function addToWishlist(productId) {
  const { data } = await apiClient.post(`/wishlist/${encodeURIComponent(productId)}`)
  return data
}

export async function removeFromWishlist(productId) {
  const { data } = await apiClient.delete(`/wishlist/${encodeURIComponent(productId)}`)
  return data
}
