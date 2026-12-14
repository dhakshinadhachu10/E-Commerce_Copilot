import apiClient from './apiClient.js'

export async function getProductReviews(productId) {
  const { data } = await apiClient.get(`/reviews/product/${encodeURIComponent(productId)}`)
  return data
}

export async function createReview(productId, payload) {
  const { data } = await apiClient.post(`/reviews/product/${encodeURIComponent(productId)}`, payload)
  return data
}

export async function deleteReview(reviewId) {
  const { data } = await apiClient.delete(`/reviews/${encodeURIComponent(reviewId)}`)
  return data
}
