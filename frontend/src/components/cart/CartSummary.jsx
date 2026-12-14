import { Link } from 'react-router-dom'
import formatPrice from '../../utils/formatPrice.js'
import Button from '../common/Button.jsx'

export default function CartSummary({ cart, showCheckoutButton = true }) {
  const subtotal = Number(cart?.subtotal || 0)
  const shipping = subtotal === 0 || subtotal >= 999 ? 0 : 79
  const tax = Math.round(subtotal * 0.18 * 100) / 100
  const total = Math.round((subtotal + shipping + tax) * 100) / 100

  return (
    <div className="space-y-4 rounded-xl border border-gray-200 bg-white p-5">
      <h2 className="text-lg font-semibold text-gray-900">Order Summary</h2>
      <div className="space-y-2 text-sm text-gray-600">
        <div className="flex justify-between">
          <span>Items ({cart?.item_count || 0})</span>
          <span>{formatPrice(subtotal)}</span>
        </div>
        <div className="flex justify-between">
          <span>Shipping</span>
          <span>{shipping === 0 ? 'Free' : formatPrice(shipping)}</span>
        </div>
        <div className="flex justify-between">
          <span>Estimated GST (18%)</span>
          <span>{formatPrice(tax)}</span>
        </div>
        <div className="flex justify-between border-t pt-2 text-base font-bold text-gray-900">
          <span>Total</span>
          <span>{formatPrice(total)}</span>
        </div>
      </div>

      {subtotal > 0 && subtotal < 999 && (
        <p className="rounded-lg bg-indigo-50 p-2.5 text-xs text-indigo-700">
          Add {formatPrice(999 - subtotal)} more for free shipping!
        </p>
      )}

      {showCheckoutButton && (
        <Link to="/checkout" className="block">
          <Button className="w-full" disabled={!cart?.items?.length}>
            Proceed to Checkout
          </Button>
        </Link>
      )}
    </div>
  )
}
