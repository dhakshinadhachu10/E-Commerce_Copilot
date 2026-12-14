import { Link } from 'react-router-dom'
import formatPrice from '../../utils/formatPrice.js'

export default function ChatProductCard({ product, onNavigate }) {
  return (
    <Link
      to={`/products/${product.id}`}
      onClick={onNavigate}
      className="flex items-center gap-3 rounded-lg border border-gray-200 bg-white p-2.5 text-left transition hover:border-indigo-300 hover:shadow-sm"
    >
      <div className="h-12 w-12 shrink-0 overflow-hidden rounded bg-gray-100">
        {product.image_url ? (
          <img src={product.image_url} alt={product.title} className="h-full w-full object-cover" />
        ) : (
          <div className="flex h-full items-center justify-center text-lg">🛍️</div>
        )}
      </div>
      <div className="min-w-0 flex-1">
        <p className="truncate text-xs font-semibold text-gray-900">{product.title}</p>
        <p className="text-[11px] text-gray-500">{product.brand} · {product.reason || product.category}</p>
      </div>
      <div className="text-right">
        <p className="text-xs font-bold text-indigo-700">{formatPrice(product.price)}</p>
        <p className="text-[10px] text-gray-400">{product.stock > 0 ? 'In stock' : 'Out'}</p>
      </div>
    </Link>
  )
}
