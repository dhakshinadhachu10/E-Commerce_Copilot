import { useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import useAuth from '../../hooks/useAuth.js'
import useCart from '../../hooks/useCart.js'
import formatPrice from '../../utils/formatPrice.js'
import Button from '../common/Button.jsx'

export default function ProductCard({ product }) {
  const { isAuthenticated } = useAuth()
  const { addItem, compareIds, toggleCompare } = useCart()
  const navigate = useNavigate()
  const [adding, setAdding] = useState(false)
  const [added, setAdded] = useState(false)

  const isCompared = compareIds.includes(product.id)

  const handleAdd = async (e) => {
    e.preventDefault()
    if (!isAuthenticated) {
      navigate('/login')
      return
    }
    setAdding(true)
    try {
      await addItem(product.id, 1)
      setAdded(true)
      setTimeout(() => setAdded(false), 1500)
    } finally {
      setAdding(false)
    }
  }

  return (
    <div className="flex flex-col justify-between overflow-hidden rounded-xl border border-gray-200 bg-white transition hover:shadow-md">
      <Link to={`/products/${product.id}`} className="block">
        <div className="relative h-44 w-full overflow-hidden bg-gray-100">
          {product.image_url ? (
            <img
              src={product.image_url}
              alt={product.title}
              className="h-full w-full object-cover transition duration-300 hover:scale-105"
            />
          ) : (
            <div className="flex h-full items-center justify-center text-3xl text-gray-300">📦</div>
          )}
          <span className="absolute left-2.5 top-2.5 rounded-full bg-white/90 px-2.5 py-0.5 text-xs font-medium text-gray-700 shadow-sm">
            {product.category}
          </span>
        </div>
        <div className="p-4">
          <div className="flex items-center justify-between text-xs text-gray-500">
            <span>{product.brand}</span>
            {product.rating > 0 && <span>★ {product.rating.toFixed(1)}</span>}
          </div>
          <h2 className="mt-1 line-clamp-1 font-semibold text-gray-900">{product.title}</h2>
          <p className="mt-1 line-clamp-2 text-xs text-gray-500">{product.description}</p>
          <div className="mt-3 flex items-center justify-between">
            <span className="text-lg font-bold text-gray-900">{formatPrice(product.price)}</span>
            <span className={`text-xs font-medium ${product.stock > 0 ? 'text-emerald-600' : 'text-red-500'}`}>
              {product.stock > 0 ? `${product.stock} left` : 'Out of stock'}
            </span>
          </div>
        </div>
      </Link>

      <div className="flex gap-2 border-t border-gray-100 px-4 py-3">
        <Button
          size="sm"
          className="flex-1"
          disabled={product.stock <= 0 || adding}
          onClick={handleAdd}
        >
          {added ? 'Added ✓' : adding ? 'Adding...' : 'Add to Cart'}
        </Button>
        <Button
          size="sm"
          variant={isCompared ? 'primary' : 'secondary'}
          onClick={() => toggleCompare(product.id)}
          title="Toggle product comparison"
        >
          {isCompared ? 'Compared' : 'Compare'}
        </Button>
      </div>
    </div>
  )
}
