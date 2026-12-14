import { useEffect, useState } from 'react'
import { getProducts } from '../services/productService.js'

export default function useProducts(queryOrParams) {
  const [state, setState] = useState({
    products: [],
    total: 0,
    page: 1,
    pageSize: 12,
    loading: true,
    error: '',
  })

  const serialized = typeof queryOrParams === 'string' ? queryOrParams : JSON.stringify(queryOrParams || {})

  useEffect(() => {
    let active = true
    setState((previous) => ({ ...previous, loading: true, error: '' }))
    const params = typeof queryOrParams === 'string' ? queryOrParams : JSON.parse(serialized)
    getProducts(params)
      .then(
        (data) =>
          active &&
          setState({
            products: data.items,
            total: data.total,
            page: data.page,
            pageSize: data.page_size,
            loading: false,
            error: '',
          }),
      )
      .catch(
        (error) =>
          active &&
          setState({
            products: [],
            total: 0,
            page: 1,
            pageSize: 12,
            loading: false,
            error: error.message,
          }),
      )
    return () => {
      active = false
    }
  }, [serialized])

  return state
}
