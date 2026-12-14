export const TOKEN_STORAGE_KEY = 'sc_access_token'
export const REFRESH_STORAGE_KEY = 'sc_refresh_token'
export const USER_STORAGE_KEY = 'sc_user'
export const COMPARE_STORAGE_KEY = 'sc_compare_ids'

export const SORT_OPTIONS = [
  { value: 'title_asc', label: 'Name (A-Z)' },
  { value: 'price_asc', label: 'Price: Low to High' },
  { value: 'price_desc', label: 'Price: High to Low' },
  { value: 'rating_desc', label: 'Top Rated' },
]

export const ORDER_STATUSES = [
  'pending',
  'confirmed',
  'packed',
  'shipped',
  'delivered',
  'cancelled',
]
