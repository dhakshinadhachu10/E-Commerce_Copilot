import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import CartSummary from '../components/cart/CartSummary.jsx'
import Button from '../components/common/Button.jsx'
import Input from '../components/common/Input.jsx'
import useCart from '../hooks/useCart.js'
import { confirmPaymentIntent, createOrder, createPaymentIntent } from '../services/orderService.js'

export default function CheckoutPage() {
  const { cart, refreshCart } = useCart()
  const navigate = useNavigate()

  const [address, setAddress] = useState({
    full_name: '',
    phone: '',
    line1: '',
    city: '',
    state: '',
    postal_code: '',
    country: 'India',
  })
  const [paymentMethod, setPaymentMethod] = useState('card')
  const [submitting, setSubmitting] = useState(false)
  const [error, setError] = useState('')

  const updateField = (field) => (e) => setAddress((prev) => ({ ...prev, [field]: e.target.value }))

  const handleCheckout = async (e) => {
    e.preventDefault()
    if (!cart.items.length) {
      setError('Your cart is empty.')
      return
    }
    setError('')
    setSubmitting(true)
    try {
      let paymentIntentId = null
      if (paymentMethod !== 'cod') {
        const subtotal = Number(cart.subtotal || 0)
        const shipping = subtotal >= 999 ? 0 : 79
        const total = Math.round((subtotal + shipping + subtotal * 0.18) * 100) / 100
        const intent = await createPaymentIntent(total, 'INR')
        await confirmPaymentIntent(intent.payment_intent_id)
        paymentIntentId = intent.payment_intent_id
      }

      await createOrder({
        shipping_address: address,
        payment_method: paymentMethod,
        payment_intent_id: paymentIntentId,
      })
      await refreshCart()
      navigate('/orders', { replace: true })
    } catch (err) {
      setError(err.message)
    } finally {
      setSubmitting(false)
    }
  }

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-bold text-gray-900">Checkout</h1>
      {error && <p className="rounded-lg bg-red-50 p-3 text-sm text-red-600">{error}</p>}

      <div className="grid gap-6 lg:grid-cols-[1fr_320px]">
        <form onSubmit={handleCheckout} className="space-y-5 rounded-2xl border border-gray-200 bg-white p-6">
          <h2 className="text-lg font-semibold text-gray-900">Shipping Address</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            <Input
              label="Full Name"
              required
              value={address.full_name}
              onChange={updateField('full_name')}
              placeholder="Aarav Nair"
            />
            <Input
              label="Phone"
              required
              value={address.phone}
              onChange={updateField('phone')}
              placeholder="9876543210"
            />
          </div>
          <Input
            label="Street Address"
            required
            value={address.line1}
            onChange={updateField('line1')}
            placeholder="42 Residency Road"
          />
          <div className="grid gap-4 sm:grid-cols-3">
            <Input label="City" required value={address.city} onChange={updateField('city')} />
            <Input label="State" required value={address.state} onChange={updateField('state')} />
            <Input
              label="Postal Code"
              required
              value={address.postal_code}
              onChange={updateField('postal_code')}
            />
          </div>

          <div className="space-y-2 pt-2">
            <h2 className="text-lg font-semibold text-gray-900">Payment Method</h2>
            <div className="grid gap-2 sm:grid-cols-3">
              {[
                { id: 'card', label: 'Credit / Debit Card' },
                { id: 'upi', label: 'UPI Instant Pay' },
                { id: 'cod', label: 'Cash on Delivery' },
              ].map((m) => (
                <label
                  key={m.id}
                  className={`flex cursor-pointer items-center gap-2 rounded-lg border p-3 text-sm ${
                    paymentMethod === m.id ? 'border-indigo-600 bg-indigo-50 font-medium' : 'border-gray-200'
                  }`}
                >
                  <input
                    type="radio"
                    name="payment_method"
                    checked={paymentMethod === m.id}
                    onChange={() => setPaymentMethod(m.id)}
                  />
                  <span>{m.label}</span>
                </label>
              ))}
            </div>
          </div>

          <Button type="submit" size="lg" className="w-full" disabled={submitting || !cart.items.length}>
            {submitting ? 'Placing Order...' : 'Place Order'}
          </Button>
        </form>

        <CartSummary cart={cart} showCheckoutButton={false} />
      </div>
    </div>
  )
}
