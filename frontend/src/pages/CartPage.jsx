import { useState } from 'react'
import { Link } from 'react-router-dom'
import CartItem from '../components/cart/CartItem.jsx'
import CartSummary from '../components/cart/CartSummary.jsx'
import Button from '../components/common/Button.jsx'
import Loader from '../components/common/Loader.jsx'
import useCart from '../hooks/useCart.js'

export default function CartPage() {
  const { cart, loading, updateItem, removeItem, clearCart } = useCart()
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const handleQty = async (productId, qty) => {
    setBusy(true)
    setError('')
    try {
      await updateItem(productId, qty)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  const handleRemove = async (productId) => {
    setBusy(true)
    setError('')
    try {
      await removeItem(productId)
    } catch (err) {
      setError(err.message)
    } finally {
      setBusy(false)
    }
  }

  if (loading && !cart.items.length) return <Loader />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Your Cart</h1>
        {cart.items.length > 0 && (
          <Button variant="secondary" size="sm" disabled={busy} onClick={clearCart}>
            Clear Cart
          </Button>
        )}
      </div>

      {error && <p className="rounded-lg bg-red-50 p-3 text-sm text-red-600">{error}</p>}

      {!cart.items.length ? (
        <div className="rounded-2xl border border-dashed border-gray-300 bg-white p-10 text-center">
          <p className="text-gray-600">Your shopping cart is empty.</p>
          <Link to="/products" className="mt-4 inline-block">
            <Button>Browse Products</Button>
          </Link>
        </div>
      ) : (
        <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
          <div className="space-y-3">
            {cart.items.map((item) => (
              <CartItem
                key={item.product_id}
                item={item}
                busy={busy}
                onUpdateQty={handleQty}
                onRemove={handleRemove}
              />
            ))}
          </div>
          <CartSummary cart={cart} />
        </div>
      )}
    </div>
  )
}
