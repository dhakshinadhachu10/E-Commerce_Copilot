import { Link } from 'react-router-dom'
import formatPrice from '../../utils/formatPrice.js'
import Button from '../common/Button.jsx'

export default function CartItem({ item, onUpdateQty, onRemove, busy }) {
  return (
    <div className="flex flex-col justify-between gap-4 rounded-xl border border-gray-200 bg-white p-4 sm:flex-row sm:items-center">
      <div className="flex items-center gap-4">
        <div className="h-16 w-16 shrink-0 overflow-hidden rounded-lg bg-gray-100">
          {item.image_url ? (
            <img src={item.image_url} alt={item.title} className="h-full w-full object-cover" />
          ) : (
            <div className="flex h-full items-center justify-center text-xl text-gray-300">📦</div>
          )}
        </div>
        <div>
          <p className="text-xs text-gray-500">{item.brand} · {item.category}</p>
          <Link to={`/products/${item.product_id}`} className="font-semibold text-gray-900 hover:text-indigo-600">
            {item.title}
          </Link>
          <p className="text-sm text-gray-600">{formatPrice(item.price)} each</p>
        </div>
      </div>

      <div className="flex items-center justify-between gap-4 sm:justify-end">
        <div className="flex items-center rounded-lg border border-gray-300">
          <button
            type="button"
            disabled={busy}
            onClick={() => onUpdateQty(item.product_id, item.quantity - 1)}
            className="px-2.5 py-1 text-sm hover:bg-gray-100 disabled:opacity-50"
          >
            −
          </button>
          <span className="px-3 text-sm font-medium">{item.quantity}</span>
          <button
            type="button"
            disabled={busy || item.quantity >= item.stock}
            onClick={() => onUpdateQty(item.product_id, item.quantity + 1)}
            className="px-2.5 py-1 text-sm hover:bg-gray-100 disabled:opacity-50"
          >
            +
          </button>
        </div>

        <span className="w-24 text-right font-semibold text-gray-900">{formatPrice(item.line_total)}</span>

        <Button variant="ghost" size="sm" disabled={busy} onClick={() => onRemove(item.product_id)}>
          Remove
        </Button>
      </div>
    </div>
  )
}
