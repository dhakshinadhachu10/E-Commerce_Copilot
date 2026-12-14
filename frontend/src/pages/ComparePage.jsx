import { useEffect, useState } from 'react'
import { Link, useSearchParams } from 'react-router-dom'
import Button from '../components/common/Button.jsx'
import Loader from '../components/common/Loader.jsx'
import useCart from '../hooks/useCart.js'
import { getProduct } from '../services/productService.js'
import formatPrice from '../utils/formatPrice.js'

export default function ComparePage() {
  const [searchParams] = useSearchParams()
  const { compareIds, toggleCompare, clearCompare } = useCart()
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)

  const paramIds = searchParams.get('ids')
  const idsToLoad = paramIds ? paramIds.split(',').filter(Boolean) : compareIds

  useEffect(() => {
    if (!idsToLoad.length) {
      setProducts([])
      setLoading(false)
      return
    }
    let active = true
    setLoading(true)
    Promise.all(idsToLoad.map((id) => getProduct(id).catch(() => null)))
      .then((res) => active && setProducts(res.filter(Boolean)))
      .finally(() => active && setLoading(false))
    return () => {
      active = false
    }
  }, [idsToLoad.join(',')])

  if (loading) return <Loader />

  if (!products.length) {
    return (
      <div className="rounded-2xl border border-dashed border-gray-300 bg-white p-10 text-center">
        <h1 className="text-xl font-bold text-gray-900">Compare Products</h1>
        <p className="mt-2 text-sm text-gray-500">
          Select up to 3 products from the catalog using the Compare button to inspect them side by side.
        </p>
        <Link to="/products" className="mt-4 inline-block">
          <Button>Browse Catalog</Button>
        </Link>
      </div>
    )
  }

  const allSpecKeys = Array.from(
    new Set(products.flatMap((p) => Object.keys(p.specs || {}))),
  )

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <h1 className="text-2xl font-bold text-gray-900">Product Comparison</h1>
        <Button variant="secondary" size="sm" onClick={clearCompare}>
          Clear All
        </Button>
      </div>

      <div className="overflow-x-auto rounded-xl border border-gray-200 bg-white">
        <table className="w-full min-w-[600px] border-collapse text-left text-sm">
          <thead>
            <tr className="border-b bg-gray-50">
              <th className="w-40 p-4 font-semibold text-gray-600">Feature</th>
              {products.map((p) => (
                <th key={p.id} className="p-4">
                  <Link to={`/products/${p.id}`} className="font-bold text-indigo-700 hover:underline">
                    {p.title}
                  </Link>
                  <div className="mt-2">
                    <Button variant="ghost" size="sm" onClick={() => toggleCompare(p.id)}>
                      Remove
                    </Button>
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y">
            <tr>
              <td className="p-4 font-medium text-gray-600">Brand</td>
              {products.map((p) => (
                <td key={p.id} className="p-4">{p.brand}</td>
              ))}
            </tr>
            <tr>
              <td className="p-4 font-medium text-gray-600">Category</td>
              {products.map((p) => (
                <td key={p.id} className="p-4">{p.category}</td>
              ))}
            </tr>
            <tr>
              <td className="p-4 font-medium text-gray-600">Price</td>
              {products.map((p) => (
                <td key={p.id} className="p-4 font-bold text-gray-900">{formatPrice(p.price)}</td>
              ))}
            </tr>
            <tr>
              <td className="p-4 font-medium text-gray-600">Rating</td>
              {products.map((p) => (
                <td key={p.id} className="p-4">{p.rating > 0 ? `★ ${p.rating.toFixed(1)}` : '—'}</td>
              ))}
            </tr>
            <tr>
              <td className="p-4 font-medium text-gray-600">Stock</td>
              {products.map((p) => (
                <td key={p.id} className="p-4">{p.stock > 0 ? `${p.stock} available` : 'Out of stock'}</td>
              ))}
            </tr>
            {allSpecKeys.map((spec) => (
              <tr key={spec}>
                <td className="p-4 font-medium text-gray-600">{spec}</td>
                {products.map((p) => (
                  <td key={p.id} className="p-4">{p.specs?.[spec] ?? '—'}</td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  )
}
