import apiClient from './apiClient.js'

export async function getProducts(queryOrParams) {
  let params = {}
  if (typeof queryOrParams === 'string') {
    if (queryOrParams) params = { q: queryOrParams }
  } else if (queryOrParams && typeof queryOrParams === 'object') {
    params = Object.fromEntries(
      Object.entries(queryOrParams).filter(([, v]) => v !== '' && v !== null && v !== undefined),
    )
  }
  const { data } = await apiClient.get('/products', { params })
  return data
}

export async function getProduct(id) {
  const { data } = await apiClient.get(`/products/${encodeURIComponent(id)}`)
  return data
}

export async function getCategories() {
  const { data } = await apiClient.get('/categories')
  return data
}

export async function semanticSearch(payload) {
  const { data } = await apiClient.post('/search/semantic', payload)
  return data
}

export async function getSimilarProducts(productId, limit = 4) {
  const { data } = await apiClient.get(`/search/recommendations/${encodeURIComponent(productId)}`, {
    params: { limit },
  })
  return data
}

export async function getPopularProducts(limit = 6) {
  const { data } = await apiClient.get('/search/recommendations/popular', { params: { limit } })
  return data
}
