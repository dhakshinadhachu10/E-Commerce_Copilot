import { createContext, useCallback, useEffect, useState } from 'react'
import useAuth from '../hooks/useAuth.js'
import * as cartService from '../services/cartService.js'
import { COMPARE_STORAGE_KEY } from '../utils/constants.js'

export const CartContext = createContext(null)

const EMPTY_CART = { items: [], item_count: 0, subtotal: 0 }

export function CartProvider({ children }) {
  const { isAuthenticated } = useAuth()
  const [cart, setCart] = useState(EMPTY_CART)
  const [loading, setLoading] = useState(false)
  const [compareIds, setCompareIds] = useState(() => {
    try {
      const saved = localStorage.getItem(COMPARE_STORAGE_KEY)
      return saved ? JSON.parse(saved) : []
    } catch {
      return []
    }
  })

  const refreshCart = useCallback(async () => {
    if (!isAuthenticated) {
      setCart(EMPTY_CART)
      return EMPTY_CART
    }
    setLoading(true)
    try {
      const data = await cartService.getCart()
      setCart(data)
      return data
    } catch {
      return EMPTY_CART
    } finally {
      setLoading(false)
    }
  }, [isAuthenticated])

  useEffect(() => {
    refreshCart()
  }, [refreshCart])

  const addItem = async (productId, quantity = 1) => {
    const updated = await cartService.addCartItem(productId, quantity)
    setCart(updated)
    return updated
  }

  const updateItem = async (productId, quantity) => {
    const updated = await cartService.updateCartItem(productId, quantity)
    setCart(updated)
    return updated
  }

  const removeItem = async (productId) => {
    const updated = await cartService.removeCartItem(productId)
    setCart(updated)
    return updated
  }

  const clearCart = async () => {
    const updated = await cartService.clearCart()
    setCart(updated)
    return updated
  }

  const toggleCompare = useCallback((productId) => {
    setCompareIds((prev) => {
      const exists = prev.includes(productId)
      const next = exists ? prev.filter((id) => id !== productId) : [...prev.slice(-2), productId]
      localStorage.setItem(COMPARE_STORAGE_KEY, JSON.stringify(next))
      return next
    })
  }, [])

  const clearCompare = useCallback(() => {
    localStorage.removeItem(COMPARE_STORAGE_KEY)
    setCompareIds([])
  }, [])

  return (
    <CartContext.Provider
      value={{
        cart,
        loading,
        refreshCart,
        addItem,
        updateItem,
        removeItem,
        clearCart,
        compareIds,
        toggleCompare,
        clearCompare,
      }}
    >
      {children}
    </CartContext.Provider>
  )
}
